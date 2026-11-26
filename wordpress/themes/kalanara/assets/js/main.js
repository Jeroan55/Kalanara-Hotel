/* =========================================================
   Site-wide behaviour: mobile menu, header on scroll,
   reveal-on-scroll, footer year.
   File: frontend-prototype/js/main.js
   Loaded with type="module", so it runs after the HTML is parsed
   and its variables don't leak into the global scope.
   ========================================================= */

/* ---------- Mobile navigation ---------- */
function initNavigation() {
  const toggle = document.querySelector("[data-nav-toggle]");
  const nav = document.querySelector("[data-nav]");
  if (!toggle || !nav) return;

  const setOpen = (open) => {
    toggle.setAttribute("aria-expanded", String(open));
    nav.classList.toggle("is-open", open);
    toggle.closest("[data-header]")?.classList.toggle("menu-open", open);
    // Stop the page behind the menu from scrolling
    document.body.style.overflow = open ? "hidden" : "";
  };

  toggle.addEventListener("click", () => {
    setOpen(toggle.getAttribute("aria-expanded") !== "true");
  });

  // Escape closes the menu and returns focus to the button (keyboard users)
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && nav.classList.contains("is-open")) {
      setOpen(false);
      toggle.focus();
    }
  });

  // Following a link inside the menu (e.g. "#booking") closes it
  nav.addEventListener("click", (event) => {
    if (event.target.closest("a")) setOpen(false);
  });

  // If the window grows to desktop size, reset the mobile state
  window.matchMedia("(min-width: 64em)").addEventListener("change", (e) => {
    if (e.matches) setOpen(false);
  });
}

/* ---------- Header becomes solid after scrolling ---------- */
function initHeader() {
  const header = document.querySelector("[data-header]");
  if (!header) return;

  const update = () => header.classList.toggle("is-scrolled", window.scrollY > 40);
  update();
  // passive: tells the browser we won't block scrolling, which keeps it smooth
  window.addEventListener("scroll", update, { passive: true });
}

/* ---------- Reveal elements as they enter the viewport ---------- */
function initReveal() {
  const items = document.querySelectorAll("[data-reveal]");
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  if (reduceMotion || !("IntersectionObserver" in window)) {
    items.forEach((el) => el.classList.add("is-visible"));
    return;
  }

  // IntersectionObserver is far cheaper than checking positions on every scroll
  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target); // animate once only
        }
      });
    },
    { rootMargin: "0px 0px -10% 0px", threshold: 0.1 }
  );

  items.forEach((el) => observer.observe(el));
}

function initYear() {
  document.querySelectorAll("[data-year]").forEach((el) => {
    el.textContent = String(new Date().getFullYear());
  });
}

initNavigation();
initHeader();
initReveal();
initYear();
