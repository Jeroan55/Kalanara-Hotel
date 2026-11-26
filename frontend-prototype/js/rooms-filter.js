/* =========================================================
   Rooms listing: filter by guests/rooms, sort, and show the
   total price for the searched dates.
   File: frontend-prototype/js/rooms-filter.js

   Prototype note: this filters by CAPACITY only. Real date-based
   availability comes from the FastAPI endpoint
   GET /api/availability in Phase 4, which replaces this logic.
   ========================================================= */

const list = document.querySelector("[data-room-list]");

if (list) {
  const cards = [...list.querySelectorAll("[data-room]")];
  const summary = document.querySelector("[data-results-summary]");
  const emptyState = document.querySelector("[data-empty]");
  const sortSelect = document.querySelector("#sort");
  const params = new URLSearchParams(window.location.search);

  const money = new Intl.NumberFormat("en-US", { maximumFractionDigits: 0 });
  const dateLabel = new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "short", year: "numeric" });

  /* ----- Read the search from the URL (untrusted: validate everything) ----- */
  const toInt = (value, min, max) => {
    const n = Number.parseInt(value, 10);
    return Number.isInteger(n) && n >= min && n <= max ? n : null;
  };
  const toDate = (value) => {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(value ?? "")) return null;
    const [y, m, d] = value.split("-").map(Number);
    return new Date(y, m - 1, d);
  };

  const guests = toInt(params.get("guests"), 1, 16);
  const rooms = toInt(params.get("rooms"), 1, 4) ?? 1;
  const checkIn = toDate(params.get("check_in"));
  const checkOut = toDate(params.get("check_out"));
  const nights = checkIn && checkOut && checkOut > checkIn
    ? Math.round((checkOut - checkIn) / 86_400_000)
    : null;
  const highlight = params.get("room_type");

  /* ----- Filter and price ----- */
  let visible = 0;
  cards.forEach((card) => {
    const capacity = Number(card.dataset.capacity);
    const fits = guests === null || guests <= capacity * rooms;
    card.hidden = !fits;
    if (fits) visible += 1;

    const total = card.querySelector("[data-total]");
    if (total) {
      total.textContent = nights
        ? `IDR ${money.format(Number(card.dataset.price) * nights * rooms)} total · ${nights} night${nights > 1 ? "s" : ""}${rooms > 1 ? ` × ${rooms} rooms` : ""}`
        : "";
    }

    card.classList.toggle("is-highlighted", fits && card.dataset.slug === highlight);

    // Keep the search on links to the room page, so its form is pre-filled
    if (window.location.search) {
      card.querySelectorAll("[data-room-link]").forEach((link) => {
        const url = new URL(link.getAttribute("href"), window.location.href);
        url.search = window.location.search;
        link.href = url.href;
      });
    }
  });

  /* ----- Summary line and empty state ----- */
  const parts = [`${visible} room type${visible === 1 ? "" : "s"}`];
  if (guests !== null) parts.push(`for ${guests} guest${guests > 1 ? "s" : ""} in ${rooms} room${rooms > 1 ? "s" : ""}`);
  if (nights) parts.push(`· ${dateLabel.format(checkIn)} – ${dateLabel.format(checkOut)}`);
  summary.textContent = parts.join(" ");
  emptyState.hidden = visible > 0;

  /* ----- Sorting (re-orders the existing DOM nodes, nothing re-rendered) ----- */
  const sorters = {
    featured: (a, b) => a.dataset.order - b.dataset.order,
    "price-asc": (a, b) => a.dataset.price - b.dataset.price,
    "price-desc": (a, b) => b.dataset.price - a.dataset.price,
    "size-desc": (a, b) => b.dataset.size - a.dataset.size,
  };
  sortSelect?.addEventListener("change", () => {
    const compare = sorters[sortSelect.value] ?? sorters.featured;
    [...cards].sort(compare).forEach((card) => list.append(card));
  });

  document.querySelector(".is-highlighted")?.scrollIntoView({ block: "center" });
}
