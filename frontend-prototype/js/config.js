/* =========================================================
   Where the reservation API lives.
   File: frontend-prototype/js/config.js

   - Development: the prototype runs on http://localhost:8080 and the
     API on http://localhost:8000, so we use the full address.
   - Production: website and API share one domain behind the reverse
     proxy, so the relative path "/api" is all we need.
   A page can override this by setting window.KALANARA_API_BASE first.
   ========================================================= */
const isLocalPrototype = ["localhost", "127.0.0.1"].includes(window.location.hostname)
  && window.location.port !== "8000";

export const API_BASE =
  window.KALANARA_API_BASE ?? (isLocalPrototype ? "http://localhost:8000/api" : "/api");
