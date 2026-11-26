/* =========================================================
   Overview page: KPIs, charts and recent reservations.
   File: admin/js/dashboard.js
   ========================================================= */
import { api } from "./api.js";
import { startApp } from "./app.js";
import { STATUS_LABELS, formatDate, formatDateTime, formatDay, formatMoney, h, showError, statusBadge } from "./ui.js";

const root = document.querySelector("[data-overview]");

await startApp();
load();

async function load() {
  root.setAttribute("aria-busy", "true");
  try {
    render(await api.stats());
  } catch (err) {
    showError(root, err, load);
  } finally {
    root.removeAttribute("aria-busy");
  }
}

function render(stats) {
  const r = stats.reservations;
  const rooms = stats.rooms;
  document.querySelector("[data-today]").textContent = `Today is ${formatDate(stats.today)}`;

  const kpi = (label, value, note, accent, money) => h("div", { class: `card kpi${accent ? " kpi--accent" : ""}${money ? " kpi--wide" : ""}` },
    h("span", { class: "kpi__label" }, label),
    h("strong", { class: `kpi__value${money ? " kpi__value--money" : ""}` }, value),
    note ? h("span", { class: "kpi__note" }, note) : null);

  root.replaceChildren(
    h("section", { "aria-label": "Today" },
      h("div", { class: "grid grid--kpi" },
        kpi("Arrivals today", stats.arrivals_today, "Pending or confirmed", true),
        kpi("Departures today", stats.departures_today, null, true),
        kpi("Occupied tonight", rooms.occupied_tonight, `of ${rooms.sellable} sellable rooms`),
        kpi("Available tonight", rooms.available_tonight, rooms.out_of_order ? `${rooms.out_of_order} out of order` : "All rooms in service"),
      )),
    h("section", { class: "section", "aria-label": "Reservations" },
      h("div", { class: "grid grid--kpi" },
        kpi("Total reservations", r.total),
        kpi("Pending", r.pending, "Need confirming"),
        kpi("Confirmed", r.confirmed),
        kpi("Cancelled", r.cancelled),
        kpi("Booked value", formatMoney(stats.booked_value), "Confirmed + completed", false, true),
      )),
    h("div", { class: "grid grid--2 section" },
      occupancyChart(stats.occupancy_next_14_days, rooms.sellable),
      h("div", { class: "grid" }, statusChart(r), roomTypeChart(stats.reservations_by_room_type)),
    ),
    recentTable(stats.recent_reservations),
  );
}

/* Column chart. The bars are decoration for sighted users; the same numbers
   are in a real table inside <details>, which screen readers can use. */
function occupancyChart(days, sellable) {
  // Scale to the busiest night (at least 10%), so quiet weeks are still readable.
  // The scale is printed under the chart, so the bars aren't misleading.
  const top = Math.min(100, Math.max(10, Math.ceil(Math.max(...days.map((d) => d.occupancy_rate)) / 10) * 10));
  const bars = days.map((d, i) => {
    const bar = h("div", { class: `columns__bar${i === 0 ? " is-today" : ""}`, title: `${formatDay(d.date)}: ${d.occupied} rooms (${d.occupancy_rate}%)` },
      h("span", {}, `${Math.round(d.occupancy_rate)}%`));
    bar.style.height = `${Math.max((100 * d.occupancy_rate) / top, 1)}%`;
    return bar;
  });
  return h("section", { class: "card", "aria-labelledby": "occ-title" },
    h("div", { class: "card__head" }, h("h2", { id: "occ-title" }, "Occupancy, next 14 days"), h("span", { class: "muted small" }, `${sellable} sellable rooms`)),
    h("div", { class: "columns", "aria-hidden": "true" }, bars),
    h("div", { class: "columns__labels", "aria-hidden": "true" }, days.map((d) => {
      const [dow, day] = formatDay(d.date).split(" ");
      return h("span", {}, h("span", { class: "dow" }, `${dow} `), day);
    })),
    h("p", { class: "chart-scale" }, `Bar height: 0–${top}% occupancy`),
    h("details", { class: "chart-data" }, h("summary", {}, "Show as table"),
      h("table", {}, h("thead", {}, h("tr", {}, h("th", {}, "Night"), h("th", { class: "num" }, "Rooms"), h("th", { class: "num" }, "Occupancy"))),
        h("tbody", {}, days.map((d) => h("tr", {}, h("td", {}, formatDate(d.date)), h("td", { class: "num" }, d.occupied), h("td", { class: "num" }, `${d.occupancy_rate}%`)))))),
  );
}

function statusChart(counts) {
  const order = ["pending", "confirmed", "completed", "cancelled"];
  const total = order.reduce((sum, s) => sum + counts[s], 0) || 1;
  const segments = order.map((s) => {
    const seg = h("div", { class: `fill--${s}`, title: `${STATUS_LABELS[s]}: ${counts[s]}` });
    seg.style.width = `${(100 * counts[s]) / total}%`;
    return seg;
  });
  return h("section", { class: "card", "aria-labelledby": "status-title" },
    h("div", { class: "card__head" }, h("h2", { id: "status-title" }, "Reservations by status")),
    h("div", { class: "stack", "aria-hidden": "true" }, segments),
    h("ul", { class: "legend" }, order.map((s) => h("li", {}, h("i", { class: `fill--${s}`, "aria-hidden": "true" }), `${STATUS_LABELS[s]} ${counts[s]}`))),
  );
}

function roomTypeChart(rows) {
  const max = Math.max(1, ...rows.map((r) => r.count));
  return h("section", { class: "card", "aria-labelledby": "type-title" },
    h("div", { class: "card__head" }, h("h2", { id: "type-title" }, "Bookings by room type"), h("span", { class: "muted small" }, "excl. cancelled")),
    rows.length
      ? h("div", { class: "hbars" }, rows.map((r) => {
        const fill = h("div", { class: "hbar__fill" });
        fill.style.width = `${(100 * r.count) / max}%`;
        return h("div", { class: "hbar" }, h("span", {}, r.name), h("div", { class: "hbar__track", "aria-hidden": "true" }, fill), h("strong", { class: "num" }, r.count));
      }))
      : h("p", { class: "muted" }, "No bookings yet."),
  );
}

function recentTable(rows) {
  return h("section", { class: "section", "aria-labelledby": "recent-title" },
    h("div", { class: "page-head" }, h("h2", { id: "recent-title" }, "Latest reservations"), h("a", { href: "reservations.html" }, "All reservations →")),
    rows.length
      ? h("div", { class: "table-wrap" }, h("table", {},
        h("thead", {}, h("tr", {}, ["Reference", "Guest", "Room", "Stay", "Status", "Received"].map((t) => h("th", { scope: "col" }, t)))),
        h("tbody", {}, rows.map((res) => h("tr", {},
          h("td", {}, h("a", { class: "ref", href: `reservations.html?id=${res.id}` }, res.booking_reference)),
          h("td", {}, res.guest.full_name),
          h("td", {}, res.room_type.name),
          h("td", { class: "nowrap" }, `${formatDate(res.check_in)} → ${formatDate(res.check_out)}`),
          h("td", {}, statusBadge(res.status)),
          h("td", { class: "nowrap muted" }, formatDateTime(res.created_at)),
        )))))
      : h("div", { class: "card state" }, h("p", {}, "No reservations yet.")),
  );
}
