/* =========================================================
   Booking bar: client-side validation.
   File: frontend-prototype/js/booking-bar.js

   Client-side validation is for the guest's convenience only.
   The FastAPI backend (Phase 3) validates everything again,
   because anyone can bypass browser JavaScript.
   ========================================================= */

const form = document.querySelector("[data-booking-form]");

/* Format a Date as "YYYY-MM-DD" in the visitor's LOCAL time.
   Pitfall: date.toISOString() converts to UTC first, so in
   Jakarta (UTC+7) it returns *yesterday* before 7 am. */
function toInputDate(date) {
  const y = date.getFullYear();
  const m = String(date.getMonth() + 1).padStart(2, "0");
  const d = String(date.getDate()).padStart(2, "0");
  return `${y}-${m}-${d}`;
}

/* Parse "YYYY-MM-DD" as a local date (new Date("2026-12-01") would be UTC). */
function fromInputDate(value) {
  const [y, m, d] = value.split("-").map(Number);
  return new Date(y, m - 1, d);
}

function addDays(date, days) {
  const copy = new Date(date);
  copy.setDate(copy.getDate() + days);
  return copy;
}

const MAX_GUESTS_PER_ROOM = 4; // largest room type capacity (Family/Presidential)
const MAX_NIGHTS = 30;

if (form) {
  const checkIn = form.querySelector("#check-in");
  const checkOut = form.querySelector("#check-out");
  const guests = form.querySelector("#guests");
  const rooms = form.querySelector("#rooms");
  const errorBox = form.querySelector("[data-booking-error]");

  const today = new Date();
  checkIn.min = toInputDate(today);
  checkOut.min = toInputDate(addDays(today, 1));

  prefillFromUrl();

  /* Carry a search from page to page: rooms.html?check_in=...&guests=2
     fills the form in again. Values from the URL are untrusted input,
     so each one is checked before use. */
  function prefillFromUrl() {
    const params = new URLSearchParams(window.location.search);
    const isDate = (v) => /^\d{4}-\d{2}-\d{2}$/.test(v ?? "");
    const setSelect = (select, value) => {
      if ([...select.options].some((o) => o.value === value)) select.value = value;
    };
    if (isDate(params.get("check_in"))) checkIn.value = params.get("check_in");
    if (isDate(params.get("check_out"))) checkOut.value = params.get("check_out");
    if (params.has("guests")) setSelect(guests, params.get("guests"));
    if (params.has("rooms")) setSelect(rooms, params.get("rooms"));
    if (checkIn.value) checkOut.min = toInputDate(addDays(fromInputDate(checkIn.value), 1));
  }

  // Keep check-out at least one night after check-in
  checkIn.addEventListener("change", () => {
    if (!checkIn.value) return;
    const nextDay = addDays(fromInputDate(checkIn.value), 1);
    checkOut.min = toInputDate(nextDay);
    if (!checkOut.value || fromInputDate(checkOut.value) <= fromInputDate(checkIn.value)) {
      checkOut.value = toInputDate(nextDay);
    }
    clearError(checkIn);
  });
  checkOut.addEventListener("change", () => clearError(checkOut));
  [guests, rooms].forEach((el) => el.addEventListener("change", () => clearError(guests)));

  form.addEventListener("submit", (event) => {
    const problem = validate();
    if (problem) {
      event.preventDefault(); // stop navigation; show the message instead
      showError(problem.field, problem.message);
    }
    // Valid: the form submits normally to rooms.html?check_in=...&check_out=...
  });

  function validate() {
    if (!checkIn.value) return { field: checkIn, message: "Please choose a check-in date." };
    if (!checkOut.value) return { field: checkOut, message: "Please choose a check-out date." };

    const inDate = fromInputDate(checkIn.value);
    const outDate = fromInputDate(checkOut.value);
    const startOfToday = fromInputDate(toInputDate(new Date()));

    if (inDate < startOfToday) {
      return { field: checkIn, message: "Check-in can't be in the past." };
    }
    if (outDate <= inDate) {
      return { field: checkOut, message: "Check-out must be at least one night after check-in." };
    }
    const nights = Math.round((outDate - inDate) / 86_400_000);
    if (nights > MAX_NIGHTS) {
      return { field: checkOut, message: `Online bookings are limited to ${MAX_NIGHTS} nights. Please contact us for longer stays.` };
    }
    const guestCount = Number(guests.value);
    const roomCount = Number(rooms.value);
    if (guestCount < roomCount) {
      return { field: guests, message: "Each room needs at least one guest." };
    }
    if (guestCount > roomCount * MAX_GUESTS_PER_ROOM) {
      return { field: guests, message: `That's more than ${MAX_GUESTS_PER_ROOM} guests per room. Please add another room.` };
    }
    return null;
  }

  function showError(field, message) {
    form.querySelectorAll("[aria-invalid]").forEach((el) => el.removeAttribute("aria-invalid"));
    field.setAttribute("aria-invalid", "true");
    field.setAttribute("aria-describedby", errorBox.id || (errorBox.id = "booking-error"));
    errorBox.textContent = message; // textContent, never innerHTML: no XSS risk
    field.focus();
  }

  function clearError(field) {
    field.removeAttribute("aria-invalid");
    errorBox.textContent = "";
  }
}
