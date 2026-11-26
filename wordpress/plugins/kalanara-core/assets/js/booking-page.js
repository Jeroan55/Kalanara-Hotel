/* =========================================================
   Booking page: confirm the stay, collect guest details, create
   the reservation through the API.
   File: frontend-prototype/js/booking-page.js

   The page has one visible "state" at a time:
   loading -> form, or missing / unavailable / error.
   ========================================================= */
import { api } from "./api.js";
import { ROOM_IMAGES, URLS } from "./config.js";
import { track } from "./analytics.js";
import { formatDate, formatMoney, plural, readStay } from "./format.js";

const page = document.querySelector("[data-booking-page]");
const STORAGE_KEY = "kalanara:booking";

/* Client-side checks mirror the API's rules, for instant feedback.
   The API checks everything again: this is convenience, not security. */
const rules = {
  full_name: (v) => (v.length < 2 ? "Please enter the guest's full name." : v.length > 120 ? "Please keep the name under 120 characters." : ""),
  email: (v) => (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v) ? "Please enter a valid email address, like name@example.com." : ""),
  phone: (v) => (!/^\+?[0-9\s\-()]{7,20}$/.test(v) ? "Please enter a phone number using digits, spaces, +, - or brackets." : ""),
  special_requests: (v) => (v.length > 1000 ? "Please keep requests under 1,000 characters." : ""),
  terms: (_, el) => (!el.checked ? "Please accept the booking terms to continue." : ""),
};
// API error field -> form field name
const API_FIELDS = { "guest.full_name": "full_name", "guest.email": "email", "guest.phone": "phone", special_requests: "special_requests" };

if (page) {
  page.querySelector("[data-retry]")?.addEventListener("click", () => window.location.reload());
  init();
}

async function init() {
  const stay = readStay();
  if (!stay.roomType || !stay.checkIn) {
    showState("missing");
    return;
  }

  showState("loading");
  let data;
  try {
    data = await api.availability({
      check_in: stay.checkIn, check_out: stay.checkOut,
      guests: stay.guests ?? 2, rooms: stay.rooms, room_type: stay.roomType,
    });
  } catch (err) {
    showState("error", err.message);
    return;
  }

  const result = data.results[0];
  if (!result) {
    showState("error", "That room type doesn't exist. Please choose a room from the list.");
  } else if (!result.bookable) {
    showState("unavailable", result.available_rooms < data.rooms
      ? `Sorry, the ${result.room_type.name} is sold out for those dates.`
      : `The ${result.room_type.name} sleeps up to ${result.room_type.capacity} guests per room. Please add a room or choose a larger suite.`);
  } else {
    renderSummary(result, data);
    setupForm(result, data);
    showState("form");
    track("begin_checkout", {
      currency: "IDR", value: result.total_price,
      items: [{ item_id: result.room_type.slug, item_name: result.room_type.name, price: result.price_per_night, quantity: data.rooms }],
    });
  }
}

function showState(name, message) {
  page.querySelectorAll("[data-state]").forEach((el) => { el.hidden = el.dataset.state !== name; });
  if (message) {
    const target = page.querySelector(`[data-state="${name}"] [data-state-message]`);
    if (target) target.textContent = message;
  }
  // Keep the "change search" links pointing at the guest's current search
  page.querySelectorAll("[data-back-to-rooms]").forEach((a) => {
    const params = new URLSearchParams(window.location.search);
    params.delete("room_type");
    a.href = `${URLS.rooms}?${params}`;
  });
}

function renderSummary(result, data) {
  const set = (field, text) => { page.querySelector(`[data-summary="${field}"]`).textContent = text; };
  const image = page.querySelector("[data-summary-image]");
  const src = ROOM_IMAGES[result.room_type.slug];
  image.hidden = !src;
  if (src) image.src = src;
  image.alt = `${result.room_type.name} at Kalanara`;
  set("room", result.room_type.name);
  set("check_in", `${formatDate(data.check_in)}, from 14:00`);
  set("check_out", `${formatDate(data.check_out)}, until 12:00`);
  set("nights", plural(data.nights, "night"));
  set("party", `${plural(data.guests, "guest")} · ${plural(data.rooms, "room")}`);
  set("rate", `${formatMoney(result.price_per_night)} per night`);
  set("total", formatMoney(result.total_price));
}

function setupForm(result, data) {
  const form = page.querySelector("[data-guest-form]");
  const submit = form.querySelector("[type=submit]");
  const alertBox = page.querySelector("[data-form-alert]");
  const requests = form.elements.special_requests;
  const counter = form.querySelector("[data-counter]");
  let sending = false;

  const errorBox = (el) => document.getElementById(`${el.id}-error`);
  const showFieldError = (el, message) => {
    if (message) el.setAttribute("aria-invalid", "true");
    else el.removeAttribute("aria-invalid");
    errorBox(el).textContent = message;
  };
  const check = (el) => {
    const value = el.type === "checkbox" ? "" : el.value.trim();
    const message = rules[el.name](value, el);
    showFieldError(el, message);
    return !message;
  };

  Object.keys(rules).forEach((name) => {
    const el = form.elements[name];
    el.addEventListener("blur", () => check(el));
    el.addEventListener(el.type === "checkbox" ? "change" : "input", () => {
      if (el.getAttribute("aria-invalid") === "true") check(el);
    });
  });
  requests.addEventListener("input", () => { counter.textContent = `${requests.value.length} / 1000`; });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (sending) return; // ignore double clicks
    alertBox.hidden = true;

    const invalid = Object.keys(rules).map((n) => form.elements[n]).filter((el) => !check(el));
    if (invalid.length) {
      invalid[0].focus();
      return;
    }

    const body = {
      room_type: result.room_type.slug,
      check_in: data.check_in,
      check_out: data.check_out,
      number_of_guests: data.guests,
      number_of_rooms: data.rooms,
      guest: {
        full_name: form.elements.full_name.value.trim(),
        email: form.elements.email.value.trim(),
        phone: form.elements.phone.value.trim(),
      },
      special_requests: requests.value.trim() || null,
    };

    sending = true;
    setLoading(true);
    try {
      const reservation = await api.createReservation(body);
      // The booking itself, without the reference or any guest details
      track("booking_request", {
        currency: "IDR", value: reservation.total_price, room_type: result.room_type.slug,
        nights: reservation.nights, guests: reservation.number_of_guests, rooms: reservation.number_of_rooms,
      });
      try {
        // Hand the result to the confirmation page without putting personal data in the URL
        sessionStorage.setItem(STORAGE_KEY, JSON.stringify(reservation));
      } catch { /* storage blocked: the confirmation page falls back to lookup */ }
      window.location.assign(`${URLS.confirmation}?ref=${encodeURIComponent(reservation.booking_reference)}`);
    } catch (err) {
      sending = false;
      setLoading(false);
      handleError(err);
    }
  });

  function setLoading(on) {
    submit.disabled = on;
    submit.setAttribute("aria-busy", String(on));
    submit.innerHTML = on ? '<span class="spinner" aria-hidden="true"></span> Sending your request…' : "Request booking";
  }

  function handleError(err) {
    if (err.code === "not_available") {
      showState("unavailable", err.message);
      window.scrollTo({ top: 0, behavior: "smooth" });
      return;
    }
    let placedInline = false;
    if (err.status === 422) {
      err.details.forEach(({ field, message }) => {
        const el = form.elements[API_FIELDS[field]];
        if (el) {
          showFieldError(el, message);
          if (!placedInline) el.focus();
          placedInline = true;
        }
      });
    }
    if (!placedInline) {
      alertBox.textContent = err.message;
      alertBox.hidden = false;
      alertBox.focus();
    }
  }
}
