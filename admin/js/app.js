/* =========================================================
   Page start-up shared by every protected dashboard page:
   check the session, show the user, wire up logout,
   and hide admin-only controls from staff.
   File: admin/js/app.js
   ========================================================= */
import { api } from "./api.js";
import { toast } from "./ui.js";

/**
 * Call first on every protected page. Resolves with the logged-in user,
 * or redirects to the login page (api.js handles the 401).
 */
export async function startApp() {
  const user = await api.me();

  document.querySelectorAll("[data-user-name]").forEach((el) => { el.textContent = user.username; });
  document.querySelectorAll("[data-user-role]").forEach((el) => { el.textContent = user.role; });

  // UX only: the API enforces permissions itself (403) whatever the page shows
  const isAdmin = user.role === "admin";
  document.querySelectorAll("[data-admin-only]").forEach((el) => { el.hidden = !isAdmin; });

  const page = window.location.pathname.split("/").pop() || "index.html";
  document.querySelectorAll(".nav a").forEach((a) => {
    if (a.getAttribute("href") === page) a.setAttribute("aria-current", "page");
  });

  document.querySelector("[data-logout]")?.addEventListener("click", async () => {
    try {
      await api.logout();
    } catch {
      toast("Logout failed, but your session will expire on its own.", { error: true });
    }
    window.location.assign("login.html");
  });

  document.body.removeAttribute("data-loading");
  return { ...user, isAdmin };
}
