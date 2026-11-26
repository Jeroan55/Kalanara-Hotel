/* =========================================================
   Confirmation page: show a booking, or look one up.
   File: frontend-prototype/js/confirmation.js

   Right after booking, the reservation is read from sessionStorage
   (it never travels in the URL). Anyone else, or the same guest
   later, can find it with reference + email through the API.
   ========================================================= */
import { api } from "./api.js";
import { formatDate, formatMoney, plural } from "./format.js";

const page = document.querySelector("[data-confirmation-page]");
const STORAGE_KEY = "kalanara:booking";
const STATUS_LABELS = {
  pending: "Awaiting confirmation",
  confirmed: "Confirmed",
  cancelled: "Cancelled",
  completed: "Completed",
};

if (page) init();

function init() {
  const ref = (new URLSearchParams(window.location.search).get("ref") ?? "").trim().toUpperCase();
  let stored = null;
  try {
    stored = JSON.parse(sessionStorage.getItem(STORAGE_KEY));
  } catch { /* nothing stored, or storage blocked */ }

  if (stored && ref && stored.booking_reference === ref) {
    render(stored, true);
  } else {
    setupLookup(ref);
  }

  page.querySelector("[data-print]")?.addEventListener("click", () => window.print());
  page.querySelector("[data-copy]")?.addEventListener("click", copyReference);
}

function show(view) {
  page.querySelectorAll("[data-view]").forEach((el) => { el.hidden = el.dataset.view !== view; });
}

/* Everything is inserted with textContent, never innerHTML: special
   requests are typed by guests and must never be run as HTML. */
function render(res, justBooked) {
  const set = (field, text) => {
    page.querySelectorAll(`[data-field="${field}"]`).forEach((el) => { el.textContent = text; });
  };
  set("reference", res.booking_reference);
  set("status", STATUS_LABELS[res.status] ?? res.status);
  set("guest_name", res.guest.full_name);
  set("guest_email", res.guest.email);
  set("guest_phone", res.guest.phone);
  set("room", res.room_type.name);
  set("check_in", `${formatDate(res.check_in)}, from 14:00`);
  set("check_out", `${formatDate(res.check_out)}, until 12:00`);
  set("nights", plural(res.nights, "night"));
  set("party", `${plural(res.number_of_guests, "guest")} · ${plural(res.number_of_rooms, "room")}`);
  set("total", formatMoney(res.total_price));
  set("requests", res.special_requests ?? "");
  page.querySelector("[data-requests-row]").hidden = !res.special_requests;
  page.querySelector("[data-status-badge]").dataset.status = res.status;

  page.querySelector("[data-heading]").textContent = justBooked ? "Booking request received" : "Your booking";
  page.querySelector("[data-intro]").textContent = justBooked
    ? `Thank you, ${res.guest.full_name}. Your request is with our reservations team, who will confirm it by email. Please keep your booking reference.`
    : "Here are the details we have for this booking.";

  show("details");
  // Make the page address shareable/bookmarkable for this booking (reference only, no personal data)
  history.replaceState(null, "", `?ref=${encodeURIComponent(res.booking_reference)}`);
  document.title = `Booking ${res.booking_reference} | Kalanara City Hotel`;
  page.querySelector("[data-heading]").focus();
}

function setupLookup(prefillRef) {
  show("lookup");
  const form = page.querySelector("[data-lookup-form]");
  const alertBox = page.querySelector("[data-lookup-alert]");
  const submit = form.querySelector("[type=submit]");
  if (prefillRef) form.elements.reference.value = prefillRef;

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    alertBox.hidden = true;
    const reference = form.elements.reference.value.trim().toUpperCase();
    const email = form.elements.email.value.trim();
    if (!/^KLN-[A-Z0-9]{6}$/.test(reference)) return fail("Booking references look like KLN-7K3M9Q.", form.elements.reference);
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) return fail("Please enter the email address used for the booking.", form.elements.email);

    submit.disabled = true;
    submit.setAttribute("aria-busy", "true");
    try {
      render(await api.lookupReservation(reference, email), false);
    } catch (err) {
      fail(err.message);
    } finally {
      submit.disabled = false;
      submit.removeAttribute("aria-busy");
    }
  });

  function fail(message, field) {
    alertBox.textContent = message;
    alertBox.hidden = false;
    (field ?? alertBox).focus();
  }
}

async function copyReference(event) {
  const button = event.currentTarget;
  const ref = page.querySelector('[data-field="reference"]').textContent;
  try {
    await navigator.clipboard.writeText(ref);
    button.textContent = "Copied";
  } catch {
    button.textContent = "Select and copy the reference above";
  }
  setTimeout(() => { button.textContent = "Copy reference"; }, 2500);
}
