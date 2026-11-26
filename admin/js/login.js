/* =========================================================
   Staff login.
   File: admin/js/login.js
   ========================================================= */
import { api, request } from "./api.js";
import { withBusy } from "./ui.js";

const form = document.querySelector("[data-login-form]");
const alertBox = document.querySelector("[data-login-alert]");

/* Only allow redirects to our own dashboard pages after login.
   Accepting any ?next= URL would let an attacker send staff a link like
   login.html?next=https://evil.example ("open redirect"). */
function safeNext() {
  const next = new URLSearchParams(window.location.search).get("next") ?? "";
  return /^[a-z-]+\.html(\?[\w=&%.-]*)?$/.test(next) && next !== "login.html" ? next : "index.html";
}

// Already logged in? Skip the form.
// (redirectOn401: false, or a logged-out visitor would be sent to this same page in a loop)
request("/auth/me", { redirectOn401: false }).then(() => window.location.replace(safeNext())).catch(() => {});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  alertBox.hidden = true;
  const username = form.elements.username.value.trim();
  const password = form.elements.password.value;
  if (!username || !password) {
    showAlert("Please enter your username and password.");
    return;
  }
  await withBusy(form.querySelector("[type=submit]"), async () => {
    try {
      await api.login(username, password);
      window.location.replace(safeNext());
    } catch (err) {
      form.elements.password.value = "";
      showAlert(err.message);
    }
  });
});

function showAlert(message) {
  alertBox.textContent = message;
  alertBox.hidden = false;
  alertBox.focus();
}
