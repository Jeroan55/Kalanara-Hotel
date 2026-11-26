/* =========================================================
   UI helpers shared by every dashboard page.
   File: admin/js/ui.js
   ========================================================= */

/**
 * Build DOM elements safely: h("td", { class: "num" }, "IDR 1,450,000")
 * Text is always inserted as text (never parsed as HTML), so a guest who
 * types <script> into "special requests" can't run code in the staff area.
 */
export function h(tag, attrs = {}, ...children) {
  const el = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs ?? {})) {
    if (value === false || value === null || value === undefined) continue;
    if (key.startsWith("on") && typeof value === "function") el.addEventListener(key.slice(2), value);
    else if (key === "dataset") Object.assign(el.dataset, value);
    // Styles go through el.style (CSSOM), never a style="" attribute, so a strict
    // Content-Security-Policy (Phase 7) doesn't block them.
    else if (key === "style") Object.assign(el.style, value);
    else el.setAttribute(key, value === true ? "" : value);
  }
  for (const child of children.flat()) {
    if (child === null || child === undefined || child === false) continue;
    el.append(child instanceof Node ? child : document.createTextNode(String(child)));
  }
  return el;
}

/* ---------- formatting ---------- */
const money = new Intl.NumberFormat("en-US", { maximumFractionDigits: 0 });
export const formatMoney = (n) => `IDR ${money.format(Number(n))}`;

export function parseDate(value) {
  const [y, m, d] = String(value).slice(0, 10).split("-").map(Number);
  return new Date(y, m - 1, d);
}
const dateFmt = new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "short", year: "numeric" });
const dayFmt = new Intl.DateTimeFormat("en-GB", { weekday: "short", day: "numeric" });
const timeFmt = new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
export const formatDate = (v) => dateFmt.format(parseDate(v));
export const formatDay = (v) => dayFmt.format(parseDate(v));
export const formatDateTime = (v) => timeFmt.format(new Date(v));
export const plural = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;

export const STATUS_LABELS = { pending: "Pending", confirmed: "Confirmed", cancelled: "Cancelled", completed: "Completed" };
export const ROOM_STATUS_LABELS = { available: "Available", maintenance: "Maintenance", out_of_service: "Out of service" };
export const statusBadge = (status) => h("span", { class: `badge badge--${status}` }, STATUS_LABELS[status] ?? status);

/* ---------- feedback ---------- */
let toastRegion;
export function toast(message, { error = false } = {}) {
  if (!toastRegion) {
    toastRegion = h("div", { class: "toasts", role: "status", "aria-live": "polite" });
    document.body.append(toastRegion);
  }
  const item = h("p", { class: `toast${error ? " toast--error" : ""}` }, message);
  toastRegion.append(item);
  setTimeout(() => item.remove(), 4500);
}

/** A button shows a spinner and can't be clicked twice while work is running. */
export async function withBusy(button, task) {
  const original = [...button.childNodes];
  button.disabled = true;
  button.setAttribute("aria-busy", "true");
  button.replaceChildren(h("span", { class: "spinner", "aria-hidden": "true" }), " Working…");
  try {
    return await task();
  } finally {
    button.disabled = false;
    button.removeAttribute("aria-busy");
    button.replaceChildren(...original);
  }
}

/** Accessible replacement for window.confirm(): resolves true/false. */
export function confirmDialog({ title, message, confirmText = "Confirm", danger = false }) {
  return new Promise((resolve) => {
    const dialog = h("dialog", { class: "modal modal--sm", "aria-labelledby": "confirm-title" },
      h("div", { class: "modal__head" }, h("h2", { id: "confirm-title" }, title)),
      h("div", { class: "modal__body" }, h("p", {}, message)),
      h("div", { class: "modal__foot" },
        h("button", { class: "btn btn--outline", type: "button", value: "cancel", onclick: () => dialog.close("cancel") }, "Go back"),
        h("button", { class: `btn ${danger ? "btn--danger" : "btn--primary"}`, type: "button", onclick: () => dialog.close("ok") }, confirmText),
      ),
    );
    dialog.addEventListener("close", () => { resolve(dialog.returnValue === "ok"); dialog.remove(); });
    document.body.append(dialog);
    dialog.showModal(); // traps focus inside and closes on Escape
  });
}

/** Loading / empty / error placeholders for a container. */
export function showLoading(container, rows = 4) {
  container.replaceChildren(...Array.from({ length: rows }, () => h("div", { class: "skeleton skeleton--row" })));
  container.setAttribute("aria-busy", "true");
}
export function showEmpty(container, title, text) {
  container.removeAttribute("aria-busy");
  container.replaceChildren(h("div", { class: "state" }, h("h2", {}, title), text ? h("p", {}, text) : null));
}
export function showError(container, err, retry) {
  container.removeAttribute("aria-busy");
  container.replaceChildren(h("div", { class: "state", role: "alert" },
    h("h2", {}, "Couldn't load this"),
    h("p", {}, err.message),
    retry ? h("button", { class: "btn btn--outline", type: "button", onclick: retry }, "Try again") : null,
  ));
}

/** Show API field errors under form inputs (details like {field: "guest.email"}). */
export function showFieldErrors(form, err, fieldMap = {}) {
  form.querySelectorAll("[aria-invalid]").forEach((el) => el.removeAttribute("aria-invalid"));
  form.querySelectorAll(".field__error").forEach((el) => { el.textContent = ""; });
  let placed = false;
  for (const { field, message } of err.details ?? []) {
    const name = fieldMap[field] ?? field?.split(".").pop();
    const input = name ? form.elements[name] : null;
    if (!input) continue;
    input.setAttribute("aria-invalid", "true");
    const box = form.querySelector(`[data-error-for="${name}"]`);
    if (box) box.textContent = message;
    if (!placed) input.focus();
    placed = true;
  }
  return placed;
}
