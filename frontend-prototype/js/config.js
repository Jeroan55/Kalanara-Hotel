/* =========================================================
   Where the API and the booking pages live.
   File: config.js (prototype: frontend-prototype/js/, WordPress: kalanara-core/assets/js/)

   WordPress prints window.KALANARA with its own URLs and API address
   (see kalanara-core/includes/assets.php). The static prototype has no
   such object, so the defaults below are used instead.
   - Development prototype: http://localhost:8080 -> API on http://localhost:8000
   - Production: website and API share one domain, so "/api" is enough
   ========================================================= */
const wp = window.KALANARA ?? {};
const isLocalPrototype = ["localhost", "127.0.0.1"].includes(window.location.hostname)
  && window.location.port !== "8000";

export const API_BASE =
  wp.apiBase ?? window.KALANARA_API_BASE ?? (isLocalPrototype ? "http://localhost:8000/api" : "/api");

export const URLS = {
  rooms: wp.urls?.rooms ?? "rooms.html",
  book: wp.urls?.book ?? "book.html",
  confirmation: wp.urls?.confirmation ?? "confirmation.html",
};

export const ROOM_IMAGES = wp.roomImages ?? {
  "deluxe-room": "images/room-deluxe.webp",
  "executive-suite": "images/room-executive.webp",
  "family-suite": "images/room-family.webp",
  "presidential-suite": "images/room-presidential.webp",
};
