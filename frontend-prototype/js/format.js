/* =========================================================
   Shared helpers: reading a stay from the URL, dates and money.
   File: frontend-prototype/js/format.js
   ========================================================= */

const money = new Intl.NumberFormat("en-US", { maximumFractionDigits: 0 });
const longDate = new Intl.DateTimeFormat("en-GB", { weekday: "short", day: "numeric", month: "short", year: "numeric" });
const shortDate = new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "short", year: "numeric" });

export const formatMoney = (amount) => `IDR ${money.format(Number(amount))}`;

/** "2026-12-10" -> local Date (never `new Date("2026-12-10")`, which is UTC midnight). */
export function parseDate(value) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(value ?? "")) return null;
  const [y, m, d] = value.split("-").map(Number);
  const date = new Date(y, m - 1, d);
  return date.getMonth() === m - 1 ? date : null; // rejects 2026-02-31
}

export const formatDate = (value) => longDate.format(typeof value === "string" ? parseDate(value) : value);
export const formatShortDate = (value) => shortDate.format(typeof value === "string" ? parseDate(value) : value);

const toInt = (value, min, max) => {
  const n = Number.parseInt(value, 10);
  return Number.isInteger(n) && n >= min && n <= max ? n : null;
};

/**
 * Read and validate a stay from the page URL (?check_in=..&check_out=..&guests=..&rooms=..).
 * The URL is user input, so every value is checked. Returns null fields when invalid.
 */
export function readStay(search = window.location.search) {
  const params = new URLSearchParams(search);
  const checkIn = parseDate(params.get("check_in"));
  const checkOut = parseDate(params.get("check_out"));
  const hasDates = Boolean(checkIn && checkOut && checkOut > checkIn);
  const roomType = params.get("room_type");
  return {
    checkIn: hasDates ? params.get("check_in") : null,
    checkOut: hasDates ? params.get("check_out") : null,
    nights: hasDates ? Math.round((checkOut - checkIn) / 86_400_000) : null,
    guests: toInt(params.get("guests"), 1, 40),
    rooms: toInt(params.get("rooms"), 1, 10) ?? 1,
    roomType: /^[a-z0-9-]{1,80}$/.test(roomType ?? "") ? roomType : null,
  };
}

export const plural = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;
