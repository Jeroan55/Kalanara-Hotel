/* =========================================================
   Guests: search, reservation history, correct details.
   File: admin/js/guests.js
   ========================================================= */
import { api } from "./api.js";
import { startApp } from "./app.js";
import {
  formatDate, formatMoney, h, showEmpty, showError, showFieldErrors, showLoading, statusBadge, toast, withBusy,
} from "./ui.js";

const PAGE_SIZE = 25;
const form = document.querySelector("[data-search]");
const results = document.querySelector("[data-results]");
const dialog = document.querySelector("[data-guest-dialog]");
let page = 1;

await startApp();
const startParams = new URLSearchParams(window.location.search); // read before loadList() tidies the URL
form.elements.q.value = startParams.get("q") ?? "";
loadList();
if (startParams.get("id")) openGuest(startParams.get("id"));

let typingTimer;
form.elements.q.addEventListener("input", () => {
  // Search as you type, but wait until typing pauses (a "debounce")
  clearTimeout(typingTimer);
  typingTimer = setTimeout(() => { page = 1; loadList(); }, 300);
});
form.addEventListener("submit", (event) => { event.preventDefault(); page = 1; loadList(); });
dialog.querySelector("[data-close]").addEventListener("click", () => dialog.close());

async function loadList() {
  const q = form.elements.q.value.trim();
  history.replaceState(null, "", q ? `?q=${encodeURIComponent(q)}` : window.location.pathname);
  showLoading(results, 6);
  try {
    const data = await api.guests({ q, limit: PAGE_SIZE, offset: (page - 1) * PAGE_SIZE });
    render(data, q);
  } catch (err) {
    showError(results, err, loadList);
  }
}

function render(data, q) {
  results.removeAttribute("aria-busy");
  if (!data.items.length) {
    return showEmpty(results, q ? `No guests match “${q}”` : "No guests yet", q ? "Search by name, email or phone." : null);
  }
  const pages = Math.ceil(data.total / PAGE_SIZE);
  results.replaceChildren(
    h("div", { class: "table-wrap" }, h("table", {},
      h("thead", {}, h("tr", {}, ["Guest", "Email", "Phone", "Bookings", "Latest check-in"].map((t, i) =>
        h("th", { scope: "col", class: i === 3 ? "num" : "" }, t)))),
      h("tbody", {}, data.items.map((g) => h("tr", { class: "is-clickable", onclick: () => openGuest(g.id) },
        h("td", {}, h("a", { href: `?id=${g.id}`, onclick: (e) => { e.preventDefault(); e.stopPropagation(); openGuest(g.id); } }, g.full_name)),
        h("td", {}, g.email),
        h("td", { class: "nowrap" }, g.phone),
        h("td", { class: "num" }, g.reservation_count),
        h("td", { class: "nowrap" }, g.last_check_in ? formatDate(g.last_check_in) : "—"),
      ))),
    )),
    h("nav", { class: "pagination", "aria-label": "Pages" },
      h("span", {}, `${data.total} guest${data.total === 1 ? "" : "s"}`),
      h("div", { class: "pagination__buttons" },
        h("button", { class: "btn btn--outline btn--sm", type: "button", disabled: page <= 1, onclick: () => { page -= 1; loadList(); } }, "← Previous"),
        h("button", { class: "btn btn--outline btn--sm", type: "button", disabled: page >= pages, onclick: () => { page += 1; loadList(); } }, "Next →"),
      )),
  );
}

async function openGuest(id) {
  const body = dialog.querySelector("[data-guest-body]");
  dialog.querySelector("[data-guest-title]").textContent = "Guest";
  showLoading(body, 5);
  if (!dialog.open) dialog.showModal();
  try {
    renderGuest(await api.guest(id));
  } catch (err) {
    showError(body, err, () => openGuest(id));
  }
}

function renderGuest(guest) {
  const body = dialog.querySelector("[data-guest-body]");
  body.removeAttribute("aria-busy");
  dialog.querySelector("[data-guest-title]").textContent = guest.full_name;

  const editForm = h("form", { class: "form-grid form-grid--2", novalidate: true },
    ...[["full_name", "Full name", "text"], ["email", "Email", "email"], ["phone", "Phone", "tel"]].map(([name, label, type]) =>
      h("div", { class: `field${name === "full_name" ? " span-2" : ""}` },
        h("label", { for: `guest-${name}` }, label),
        h("input", { id: `guest-${name}`, name, type, value: guest[name], required: true }),
        h("p", { class: "field__error", "data-error-for": name }))),
    h("div", { class: "span-2" }, h("button", { class: "btn btn--primary btn--sm", type: "submit" }, "Save details")),
  );
  editForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    await withBusy(editForm.querySelector("[type=submit]"), async () => {
      try {
        const updated = await api.updateGuest(guest.id, {
          full_name: editForm.elements.full_name.value.trim(),
          email: editForm.elements.email.value.trim(),
          phone: editForm.elements.phone.value.trim(),
        });
        toast("Guest details saved.");
        renderGuest(updated);
        loadList();
      } catch (err) {
        if (!showFieldErrors(editForm, err)) toast(err.message, { error: true });
      }
    });
  });

  const spent = guest.reservations.filter((r) => r.status !== "cancelled").reduce((sum, r) => sum + Number(r.total_price), 0);
  body.replaceChildren(
    h("p", { class: "muted small" }, `Guest since ${formatDate(guest.created_at)} · ${guest.reservations.length} booking(s) · ${formatMoney(spent)} booked (excl. cancelled)`),
    h("h3", {}, "Reservation history"),
    guest.reservations.length
      ? h("div", { class: "table-wrap" }, h("table", {},
        h("thead", {}, h("tr", {}, ["Reference", "Room", "Stay", "Total", "Status"].map((t) => h("th", { scope: "col" }, t)))),
        h("tbody", {}, guest.reservations.map((r) => h("tr", {},
          h("td", {}, h("a", { class: "ref", href: `reservations.html?id=${r.id}` }, r.booking_reference)),
          h("td", {}, r.room_type.name),
          h("td", { class: "nowrap" }, `${formatDate(r.check_in)} · ${r.nights}n`),
          h("td", { class: "nowrap" }, formatMoney(r.total_price)),
          h("td", {}, statusBadge(r.status)),
        )))))
      : h("p", { class: "muted" }, "No reservations."),
    h("details", {}, h("summary", {}, "Correct contact details"), h("div", { class: "section" }, editForm)),
  );
}
