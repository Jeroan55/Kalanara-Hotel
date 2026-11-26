/* =========================================================
   Reservations: search, filter, page through, and manage one.
   File: admin/js/reservations.js

   The filters live in the page URL (?q=&status=&page=), so a filtered
   list can be bookmarked or shared with a colleague, and the browser's
   Back button works. ?id=123 opens that reservation.
   ========================================================= */
import { api } from "./api.js";
import { startApp } from "./app.js";
import {
  confirmDialog, formatDate, formatDateTime, formatMoney, h, parseDate, plural, showEmpty, showError,
  showFieldErrors, showLoading, statusBadge, toast, withBusy,
} from "./ui.js";

const PAGE_SIZE = 20;
const form = document.querySelector("[data-filters]");
const results = document.querySelector("[data-results]");
const dialog = document.querySelector("[data-detail]");
const user = await startApp();

readFiltersFromUrl();
loadList();
const openId = new URLSearchParams(window.location.search).get("id");
if (openId) openDetail(openId);

form.addEventListener("submit", (event) => {
  event.preventDefault();
  setUrl({ page: 1 });
  loadList();
});
form.addEventListener("reset", () => setTimeout(() => { setUrl({ page: 1 }); loadList(); }));
form.elements.status.addEventListener("change", () => form.requestSubmit());
window.addEventListener("popstate", () => { readFiltersFromUrl(); loadList(); });

/* ---------------- list ---------------- */
function currentFilters() {
  const p = new URLSearchParams(window.location.search);
  return {
    q: p.get("q") ?? "", status: p.get("status") ?? "", check_in_from: p.get("from") ?? "",
    check_in_to: p.get("to") ?? "", sort: p.get("sort") ?? "created_desc",
    page: Math.max(1, Number.parseInt(p.get("page"), 10) || 1),
  };
}

function readFiltersFromUrl() {
  const f = currentFilters();
  form.elements.q.value = f.q;
  form.elements.status.value = f.status;
  form.elements.from.value = f.check_in_from;
  form.elements.to.value = f.check_in_to;
  form.elements.sort.value = f.sort;
}

function setUrl({ page, id } = {}) {
  const p = new URLSearchParams();
  const values = { q: form.elements.q.value.trim(), status: form.elements.status.value, from: form.elements.from.value,
    to: form.elements.to.value, sort: form.elements.sort.value === "created_desc" ? "" : form.elements.sort.value };
  Object.entries(values).forEach(([k, v]) => v && p.set(k, v));
  const pageNumber = page ?? currentFilters().page;
  if (pageNumber > 1) p.set("page", pageNumber);
  if (id) p.set("id", id);
  history.pushState(null, "", `?${p}`);
}

async function loadList() {
  const f = currentFilters();
  showLoading(results, 6);
  try {
    const data = await api.reservations({
      q: f.q, status: f.status, check_in_from: f.check_in_from, check_in_to: f.check_in_to, sort: f.sort,
      limit: PAGE_SIZE, offset: (f.page - 1) * PAGE_SIZE,
    });
    renderList(data, f);
  } catch (err) {
    showError(results, err, loadList);
  }
}

function renderList(data, f) {
  results.removeAttribute("aria-busy");
  if (!data.items.length) {
    const filtered = f.q || f.status || f.check_in_from || f.check_in_to;
    showEmpty(results, filtered ? "No reservations match these filters" : "No reservations yet",
      filtered ? "Try a different search or clear the filters." : "New bookings from the website will appear here.");
    return;
  }
  const first = data.offset + 1;
  const last = data.offset + data.items.length;
  const pages = Math.ceil(data.total / PAGE_SIZE);
  const go = (page) => { setUrl({ page }); loadList(); results.scrollIntoView({ block: "start" }); };

  results.replaceChildren(
    h("div", { class: "table-wrap" }, h("table", {},
      h("caption", { class: "visually-hidden" }, "Reservations"),
      h("thead", {}, h("tr", {}, ["Reference", "Guest", "Room type", "Check-in", "Nights", "Guests", "Total", "Status"]
        .map((t, i) => h("th", { scope: "col", class: i >= 4 && i <= 6 ? "num" : "" }, t)))),
      h("tbody", {}, data.items.map((res) => h("tr", { class: "is-clickable", onclick: () => openDetail(res.id) },
        h("td", {}, h("a", { class: "ref", href: `?id=${res.id}`, onclick: (e) => { e.preventDefault(); e.stopPropagation(); openDetail(res.id); } }, res.booking_reference)),
        h("td", {}, h("div", {}, res.guest.full_name), h("div", { class: "muted small" }, res.guest.email)),
        h("td", {}, res.room_type.name, res.number_of_rooms > 1 ? ` × ${res.number_of_rooms}` : ""),
        h("td", { class: "nowrap" }, formatDate(res.check_in)),
        h("td", { class: "num" }, res.nights),
        h("td", { class: "num" }, res.number_of_guests),
        h("td", { class: "num nowrap" }, formatMoney(res.total_price)),
        h("td", {}, statusBadge(res.status)),
      ))),
    )),
    h("nav", { class: "pagination", "aria-label": "Pages" },
      h("span", { "aria-live": "polite" }, `Showing ${first}–${last} of ${data.total}`),
      h("div", { class: "pagination__buttons" },
        h("button", { class: "btn btn--outline btn--sm", type: "button", disabled: f.page <= 1, onclick: () => go(f.page - 1) }, "← Previous"),
        h("span", { class: "muted small" }, `Page ${f.page} of ${pages}`),
        h("button", { class: "btn btn--outline btn--sm", type: "button", disabled: f.page >= pages, onclick: () => go(f.page + 1) }, "Next →"),
      )),
  );
}

/* ---------------- detail dialog ---------------- */
async function openDetail(id) {
  if (new URLSearchParams(window.location.search).get("id") !== String(id)) setUrl({ id });
  const body = dialog.querySelector("[data-detail-body]");
  dialog.querySelector("[data-detail-title]").textContent = "Reservation";
  dialog.querySelector("[data-detail-actions]").replaceChildren();
  showLoading(body, 5);
  if (!dialog.open) dialog.showModal();
  try {
    renderDetail(await api.reservation(id));
  } catch (err) {
    showError(body, err, () => openDetail(id));
  }
}

dialog.addEventListener("close", () => {
  const p = new URLSearchParams(window.location.search);
  if (p.has("id")) {
    p.delete("id");
    history.pushState(null, "", `?${p}`);
  }
});
dialog.querySelector("[data-close]").addEventListener("click", () => dialog.close());

function renderDetail(res) {
  const body = dialog.querySelector("[data-detail-body]");
  body.removeAttribute("aria-busy");
  dialog.querySelector("[data-detail-title]").replaceChildren(res.booking_reference, " ", statusBadge(res.status));

  const editForm = h("form", { class: "form-grid form-grid--2", novalidate: true },
    h("div", { class: "field" },
      h("label", { for: "edit-guests" }, "Guests"),
      h("input", { id: "edit-guests", name: "number_of_guests", type: "number", min: 1, max: 40, value: res.number_of_guests }),
      h("p", { class: "field__error", "data-error-for": "number_of_guests" })),
    h("div", { class: "field span-2" },
      h("label", { for: "edit-requests" }, "Special requests"),
      h("textarea", { id: "edit-requests", name: "special_requests", maxlength: 1000 }, res.special_requests ?? ""),
      h("p", { class: "field__error", "data-error-for": "special_requests" })),
    h("div", { class: "span-2" }, h("button", { class: "btn btn--outline btn--sm", type: "submit" }, "Save changes")),
  );
  editForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    await withBusy(editForm.querySelector("[type=submit]"), async () => {
      try {
        const updated = await api.updateReservation(res.id, {
          number_of_guests: Number(editForm.elements.number_of_guests.value),
          special_requests: editForm.elements.special_requests.value.trim() || null,
        });
        toast("Reservation updated.");
        renderDetail(updated);
        loadList();
      } catch (err) {
        if (!showFieldErrors(editForm, err)) toast(err.message, { error: true });
      }
    });
  });

  const editable = res.status === "pending" || res.status === "confirmed";
  body.replaceChildren(
    h("dl", { class: "dl" },
      h("dt", {}, "Guest"), h("dd", {}, h("a", { href: `guests.html?id=${res.guest.id}` }, res.guest.full_name)),
      h("dt", {}, "Email"), h("dd", {}, h("a", { href: `mailto:${res.guest.email}` }, res.guest.email)),
      h("dt", {}, "Phone"), h("dd", {}, res.guest.phone),
      h("dt", {}, "Room type"), h("dd", {}, res.room_type.name, res.number_of_rooms > 1 ? ` × ${res.number_of_rooms}` : ""),
      h("dt", {}, "Assigned room"), h("dd", {}, res.rooms.length ? res.rooms.join(", ") : "Released (cancelled)"),
      h("dt", {}, "Stay"), h("dd", {}, `${formatDate(res.check_in)} → ${formatDate(res.check_out)} (${plural(res.nights, "night")})`),
      h("dt", {}, "Guests"), h("dd", {}, res.number_of_guests),
      h("dt", {}, "Total"), h("dd", {}, formatMoney(res.total_price)),
      h("dt", {}, "Requests"), h("dd", {}, res.special_requests ?? "—"),
      h("dt", {}, "Received"), h("dd", {}, formatDateTime(res.created_at)),
      h("dt", {}, "Last change"), h("dd", {}, formatDateTime(res.updated_at)),
    ),
    editable ? h("details", {}, h("summary", {}, "Edit guest count or requests"), h("div", { class: "section" }, editForm)) : null,
  );
  renderActions(res);
}

function renderActions(res) {
  const actions = dialog.querySelector("[data-detail-actions]");
  const today = new Date(); today.setHours(0, 0, 0, 0);
  const button = (label, cls, handler) => h("button", { class: `btn ${cls}`, type: "button", onclick: (e) => handler(e.currentTarget) }, label);
  const items = [];

  const change = (status, verb) => async (btn) => {
    await withBusy(btn, async () => {
      try {
        const updated = await api.setStatus(res.id, status);
        toast(`${updated.booking_reference} ${verb}.`);
        renderDetail(updated);
        loadList();
      } catch (err) {
        toast(err.message, { error: true });
      }
    });
  };

  if (user.isAdmin) {
    items.push(button("Delete", "btn--ghost", async (btn) => {
      const ok = await confirmDialog({ title: `Delete ${res.booking_reference}?`, danger: true, confirmText: "Delete permanently",
        message: "This removes the reservation and its history for good. To keep a record, cancel it instead." });
      if (!ok) return;
      await withBusy(btn, async () => {
        try {
          await api.deleteReservation(res.id);
          toast(`${res.booking_reference} deleted.`);
          dialog.close();
          loadList();
        } catch (err) { toast(err.message, { error: true }); }
      });
    }));
  }
  if (res.status === "pending" || res.status === "confirmed") {
    items.push(button("Cancel reservation", "btn--outline", async (btn) => {
      const ok = await confirmDialog({ title: `Cancel ${res.booking_reference}?`, danger: true, confirmText: "Cancel reservation",
        message: `${res.guest.full_name}'s ${res.room_type.name} for ${formatDate(res.check_in)} will be released for other guests. This can't be undone.` });
      if (ok) await change("cancelled", "cancelled")(btn);
    }));
  }
  if (res.status === "confirmed" && parseDate(res.check_out) <= today) {
    items.push(button("Mark completed", "btn--primary", change("completed", "marked completed")));
  }
  if (res.status === "pending") {
    items.push(button("Confirm reservation", "btn--primary", change("confirmed", "confirmed")));
  }
  actions.replaceChildren(...items);
}
