/* =========================================================
   Click-to-load Google Map.
   File: map.js

   The map is an <iframe> from Google, which sets cookies and tells
   Google the visitor's IP address. So it only loads when the visitor
   asks for it; until then a placeholder and a plain link are shown.
   ========================================================= */
document.addEventListener("click", (event) => {
  const button = event.target.closest("[data-map-load]");
  if (!button) return;
  const box = button.closest("[data-map]");
  const query = box.dataset.mapQuery;
  const iframe = document.createElement("iframe");
  iframe.src = `https://maps.google.com/maps?q=${encodeURIComponent(query)}&z=15&output=embed`;
  iframe.title = `Map showing ${query}`;
  iframe.loading = "lazy";
  iframe.referrerPolicy = "no-referrer-when-downgrade";
  iframe.className = "location__iframe";
  box.replaceChildren(iframe);
});
