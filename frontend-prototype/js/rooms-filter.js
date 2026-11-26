/* =========================================================
   Rooms listing: live availability, prices and sorting.
   File: frontend-prototype/js/rooms-filter.js

   With dates in the URL, the page asks the API which room types are
   free and what the stay costs. Without dates, or if the API can't be
   reached, it falls back to filtering by guest capacity, so the page
   is always usable.
   ========================================================= */
import { api } from "./api.js";
import { URLS } from "./config.js";
import { daysAhead, track } from "./analytics.js";
import { formatMoney, formatShortDate, plural, readStay } from "./format.js";

const list = document.querySelector("[data-room-list]");

if (list) {
  const cards = [...list.querySelectorAll("[data-room]")];
  const summary = document.querySelector("[data-results-summary]");
  const emptyState = document.querySelector("[data-empty]");
  const sortSelect = document.querySelector("#sort");
  const liveStatus = document.querySelector("[data-live-status]");
  const stay = readStay();

  keepSearchOnRoomLinks();
  sortSelect?.addEventListener("change", sortCards);

  if (stay.checkIn) {
    loadLiveAvailability();
  } else {
    applyCapacityFilter();
  }

  /* ---------- live mode ---------- */
  async function loadLiveAvailability() {
    list.setAttribute("aria-busy", "true");
    summary.textContent = "Checking live availability…";
    try {
      const data = await api.availability({
        check_in: stay.checkIn, check_out: stay.checkOut,
        guests: stay.guests ?? 2, rooms: stay.rooms,
      });
      renderLive(data);
    } catch (err) {
      applyCapacityFilter();
      setLiveStatus(`Live availability couldn't be loaded: ${err.message} Showing standard rates instead.`, "warning");
    } finally {
      list.removeAttribute("aria-busy");
    }
  }

  function renderLive(data) {
    const results = new Map(data.results.map((r) => [r.room_type.slug, r]));
    let bookable = 0;

    cards.forEach((card) => {
      const result = results.get(card.dataset.slug);
      card.hidden = !result; // a room type the hotel no longer sells
      if (!result) return;

      const badge = card.querySelector("[data-availability]");
      const book = card.querySelector("[data-book-link]");
      card.dataset.bookable = result.bookable ? "1" : "0";
      card.querySelector("[data-total]").textContent =
        `${formatMoney(result.total_price)} total · ${plural(data.nights, "night")}` +
        (data.rooms > 1 ? ` × ${data.rooms} rooms` : "");
      badge.hidden = false;

      if (result.bookable) {
        bookable += 1;
        const few = result.available_rooms <= 3;
        badge.textContent = few ? `Only ${result.available_rooms} left for your dates` : "Available for your dates";
        badge.className = `room-card__availability${few ? " is-low" : ""}`;
        card.classList.remove("is-unavailable");
        book.href = bookingUrl(card.dataset.slug, data);
        book.removeAttribute("aria-disabled");
        book.textContent = "Book this room";
      } else {
        badge.textContent = result.available_rooms < data.rooms
          ? "Sold out for your dates"
          : `Sleeps up to ${result.room_type.capacity} per room. Add a room to book.`;
        badge.className = "room-card__availability is-none";
        card.classList.add("is-unavailable");
        book.removeAttribute("href"); // a link without href can't be clicked or focused
        book.setAttribute("aria-disabled", "true");
        book.textContent = "Not available";
      }
    });

    summary.textContent =
      `${bookable} of ${data.results.length} room types available · ` +
      `${formatShortDate(data.check_in)} – ${formatShortDate(data.check_out)} · ${plural(data.guests, "guest")}`;
    emptyState.hidden = bookable > 0;
    setLiveStatus("Live availability and prices for your dates.", "ok");
    // Anonymous search facts only: no personal data (see analytics.js)
    track("search_availability", {
      nights: data.nights, guests: data.guests, rooms: data.rooms,
      days_ahead: daysAhead(data.check_in), room_types_available: bookable,
    });
    sortCards();
    highlightRequestedRoom();
  }

  function bookingUrl(slug, data) {
    const params = new URLSearchParams({
      room_type: slug, check_in: data.check_in, check_out: data.check_out,
      guests: String(data.guests), rooms: String(data.rooms),
    });
    return `${URLS.book}?${params}`;
  }

  /* ---------- fallback mode (no dates, or API unavailable) ---------- */
  function applyCapacityFilter() {
    let visible = 0;
    cards.forEach((card) => {
      const fits = stay.guests === null || stay.guests <= Number(card.dataset.capacity) * stay.rooms;
      card.hidden = !fits;
      if (fits) visible += 1;
      card.querySelector("[data-total]").textContent = stay.nights
        ? `${formatMoney(Number(card.dataset.price) * stay.nights * stay.rooms)} total · ${plural(stay.nights, "night")}`
        : "";
    });
    const parts = [plural(visible, "room type")];
    if (stay.guests !== null) parts.push(`for ${plural(stay.guests, "guest")} in ${plural(stay.rooms, "room")}`);
    summary.textContent = parts.join(" ");
    emptyState.hidden = visible > 0;
    highlightRequestedRoom();
  }

  /* ---------- shared ---------- */
  function sortCards() {
    const sorters = {
      featured: (a, b) => a.dataset.order - b.dataset.order,
      "price-asc": (a, b) => a.dataset.price - b.dataset.price,
      "price-desc": (a, b) => b.dataset.price - a.dataset.price,
      "size-desc": (a, b) => b.dataset.size - a.dataset.size,
    };
    const compare = sorters[sortSelect?.value] ?? sorters.featured;
    // Bookable rooms always come first; then the chosen order
    const rank = (card) => (card.dataset.bookable === "0" ? 1 : 0);
    [...cards].sort((a, b) => rank(a) - rank(b) || compare(a, b)).forEach((card) => list.append(card));
  }

  function keepSearchOnRoomLinks() {
    if (!window.location.search) return;
    cards.forEach((card) => card.querySelectorAll("[data-room-link]").forEach((link) => {
      const url = new URL(link.getAttribute("href"), window.location.href);
      url.search = window.location.search;
      link.href = url.href;
    }));
  }

  function highlightRequestedRoom() {
    cards.forEach((card) => card.classList.toggle("is-highlighted", !card.hidden && card.dataset.slug === stay.roomType));
    document.querySelector(".is-highlighted")?.scrollIntoView({ block: "center" });
  }

  function setLiveStatus(text, tone) {
    if (!liveStatus) return;
    liveStatus.textContent = text;
    liveStatus.dataset.tone = tone;
  }
}
