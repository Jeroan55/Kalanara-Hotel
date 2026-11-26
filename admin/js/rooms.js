/* =========================================================
   Rooms: room types & prices (admin) and the physical room board.
   File: admin/js/rooms.js
   ========================================================= */
import { api, fetchWordPressRooms } from "./api.js";
import { startApp } from "./app.js";
import {
  ROOM_STATUS_LABELS, confirmDialog, formatMoney, h, showEmpty, showError, showFieldErrors, showLoading, toast, withBusy,
} from "./ui.js";

const typesBox = document.querySelector("[data-room-types]");
const boardBox = document.querySelector("[data-room-board]");
const boardFilters = document.querySelector("[data-board-filters]");
const typeDialog = document.querySelector("[data-type-dialog]");
const roomDialog = document.querySelector("[data-room-dialog]");
const user = await startApp();
let roomTypes = [];
let wpRooms = new Map(); // photos and page links from WordPress

document.querySelector("[data-add-type]").addEventListener("click", () => openTypeDialog());
document.querySelector("[data-add-room]").addEventListener("click", () => openRoomDialog());
boardFilters.addEventListener("change", loadBoard);
document.querySelectorAll("dialog [data-close]").forEach((b) => b.addEventListener("click", () => b.closest("dialog").close()));

await loadTypes();
loadBoard();

/* ---------------- room types ---------------- */
async function loadTypes() {
  showLoading(typesBox, 4);
  try {
    // Both requests run at the same time; WordPress being down doesn't block the list
    [roomTypes, wpRooms] = await Promise.all([api.roomTypes(), fetchWordPressRooms()]);
    renderTypes();
    fillTypeSelects();
  } catch (err) {
    showError(typesBox, err, loadTypes);
  }
}

function renderTypes() {
  typesBox.removeAttribute("aria-busy");
  if (!roomTypes.length) return showEmpty(typesBox, "No room types yet", "Add the first room type to start selling rooms.");
  typesBox.replaceChildren(h("div", { class: "table-wrap" }, h("table", {},
    h("thead", {}, h("tr", {}, ["", "Room type", "Guests", "Size", "Beds", "Rooms", "Price / night", "Status", "Website page", ""].map((t, i) =>
      h("th", { scope: "col", class: [2, 3, 5, 6].includes(i) ? "num" : "" }, t ? t : h("span", { class: "visually-hidden" }, i ? "Actions" : "Photo"))))),
    h("tbody", {}, roomTypes.map((rt) => { const wp = wpRooms.get(rt.slug); return h("tr", {},
      h("td", {}, wp?.thumb ? h("img", { class: "rt-thumb", src: wp.thumb, alt: "", width: 64, height: 48, loading: "lazy" }) : h("span", { class: "rt-thumb rt-thumb--empty", "aria-hidden": "true" })),
      h("td", {}, h("strong", {}, rt.name), h("div", { class: "muted small" }, rt.slug)),
      h("td", { class: "num" }, rt.capacity),
      h("td", { class: "num nowrap" }, `${rt.room_size_sqm} m²`),
      h("td", {}, rt.bed_configuration),
      h("td", { class: "num" }, rt.room_count),
      h("td", { class: "num nowrap" }, formatMoney(rt.base_price)),
      h("td", {}, h("span", { class: `badge badge--${rt.is_active ? "available" : "inactive"}` }, rt.is_active ? "On sale" : "Not on sale")),
      h("td", { class: "nowrap small" }, wp
        ? [wp.view ? [h("a", { href: wp.view, target: "_blank", rel: "noopener" }, "View"), " · "] : null,
          h("a", { href: wp.edit, target: "_blank", rel: "noopener" }, "Edit in WordPress")]
        : h("span", { class: "muted" }, wpRooms.size ? "No page yet" : "—")),
      h("td", { class: "nowrap" }, user.isAdmin
        ? h("button", { class: "btn btn--outline btn--sm", type: "button", onclick: () => openTypeDialog(rt) }, "Edit")
        : null),
    ); })),
  )));
}

function fillTypeSelects() {
  document.querySelectorAll("select[data-type-options]").forEach((select) => {
    const keep = select.value;
    const first = select.dataset.typeOptions === "all" ? [h("option", { value: "" }, "All room types")] : [];
    select.replaceChildren(...first, ...roomTypes.map((rt) => h("option", { value: rt.id }, rt.name)));
    select.value = keep;
  });
}

const slugify = (text) => text.toLowerCase().normalize("NFKD").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 80);

function openTypeDialog(rt = null) {
  const form = typeDialog.querySelector("form");
  form.reset();
  showFieldErrors(form, { details: [] });
  typeDialog.querySelector("[data-type-title]").textContent = rt ? `Edit ${rt.name}` : "New room type";
  form.dataset.id = rt?.id ?? "";
  if (rt) {
    for (const key of ["name", "slug", "description", "capacity", "bed_configuration", "room_size_sqm", "base_price"]) {
      form.elements[key].value = rt[key];
    }
    form.elements.amenities.value = rt.amenities.join(", ");
    form.elements.is_active.checked = rt.is_active;
  } else {
    form.elements.is_active.checked = true;
  }
  form.elements.slug.dataset.touched = rt ? "1" : "";
  typeDialog.querySelector("[data-deactivate]").hidden = !rt || !rt.is_active;
  typeDialog.showModal();
}

{
  const form = typeDialog.querySelector("form");
  // Suggest a URL slug from the name until the admin edits the slug themselves
  form.elements.name.addEventListener("input", () => {
    if (!form.elements.slug.dataset.touched) form.elements.slug.value = slugify(form.elements.name.value);
  });
  form.elements.slug.addEventListener("input", () => { form.elements.slug.dataset.touched = "1"; });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const body = {
      name: form.elements.name.value.trim(),
      slug: form.elements.slug.value.trim(),
      description: form.elements.description.value.trim(),
      capacity: Number(form.elements.capacity.value),
      bed_configuration: form.elements.bed_configuration.value.trim(),
      room_size_sqm: Number(form.elements.room_size_sqm.value),
      base_price: Number(form.elements.base_price.value),
      amenities: form.elements.amenities.value.split(",").map((a) => a.trim()).filter(Boolean),
      is_active: form.elements.is_active.checked,
    };
    const id = form.dataset.id;
    await withBusy(form.querySelector("[type=submit]"), async () => {
      try {
        await (id ? api.updateRoomType(id, body) : api.createRoomType(body));
        toast(id ? `${body.name} updated.` : `${body.name} created.`);
        typeDialog.close();
        loadTypes();
      } catch (err) {
        if (!showFieldErrors(form, err)) toast(err.message, { error: true });
      }
    });
  });

  typeDialog.querySelector("[data-deactivate]").addEventListener("click", async (event) => {
    const rt = roomTypes.find((t) => String(t.id) === form.dataset.id);
    const ok = await confirmDialog({
      title: `Stop selling ${rt.name}?`, danger: true, confirmText: "Stop selling",
      message: "Guests won't be able to book it. Existing reservations stay as they are, and you can put it back on sale at any time.",
    });
    if (!ok) return;
    await withBusy(event.currentTarget, async () => {
      try {
        await api.deactivateRoomType(rt.id);
        toast(`${rt.name} is no longer on sale.`);
        typeDialog.close();
        loadTypes();
      } catch (err) { toast(err.message, { error: true }); }
    });
  });
}

/* ---------------- physical rooms ---------------- */
async function loadBoard() {
  showLoading(boardBox, 5);
  try {
    const rooms = await api.rooms({ room_type_id: boardFilters.elements.type.value, status: boardFilters.elements.status.value });
    renderBoard(rooms);
  } catch (err) {
    showError(boardBox, err, loadBoard);
  }
}

function renderBoard(rooms) {
  boardBox.removeAttribute("aria-busy");
  if (!rooms.length) return showEmpty(boardBox, "No rooms match", "Change the filters above.");
  const floors = Map.groupBy ? Map.groupBy(rooms, (r) => r.floor) : rooms.reduce((m, r) => m.set(r.floor, [...(m.get(r.floor) ?? []), r]), new Map());
  const occupied = rooms.filter((r) => r.occupied_tonight).length;
  boardBox.replaceChildren(
    h("p", { class: "muted small" }, `${rooms.length} rooms shown · ${occupied} occupied tonight`),
    ...[...floors.entries()].sort((a, b) => b[0] - a[0]).map(([floor, list]) => h("div", { class: "floor" },
      h("span", { class: "floor__label" }, `Floor ${floor}`),
      h("div", { class: "tiles" }, list.map((room) => h("button", {
        class: "tile", type: "button", dataset: { status: room.status }, onclick: () => openRoomDialog(room),
        "aria-label": `Room ${room.room_number}, ${room.room_type.name}, ${ROOM_STATUS_LABELS[room.status]}${room.occupied_tonight ? ", occupied tonight" : ""}`,
      },
      h("strong", {}, room.room_number),
      h("span", {}, room.room_type.name),
      h("span", { class: room.occupied_tonight ? "occupied" : "" }, room.occupied_tonight ? "Occupied tonight" : ROOM_STATUS_LABELS[room.status]),
      ))),
    )),
  );
}

function openRoomDialog(room = null) {
  const form = roomDialog.querySelector("form");
  form.reset();
  showFieldErrors(form, { details: [] });
  form.dataset.id = room?.id ?? "";
  roomDialog.querySelector("[data-room-title]").textContent = room ? `Room ${room.room_number}` : "Add a room";
  if (room) {
    form.elements.room_type_id.value = room.room_type.id;
    form.elements.room_number.value = room.room_number;
    form.elements.floor.value = room.floor;
    form.elements.status.value = room.status;
  }
  // Staff may only change the status; admins can edit everything
  for (const name of ["room_type_id", "room_number", "floor"]) form.elements[name].disabled = !user.isAdmin;
  roomDialog.querySelector("[data-occupied-note]").hidden = !room?.occupied_tonight;
  roomDialog.showModal();
}

{
  const form = roomDialog.querySelector("form");
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const id = form.dataset.id;
    const body = user.isAdmin
      ? { room_type_id: Number(form.elements.room_type_id.value), room_number: form.elements.room_number.value.trim(),
        floor: Number(form.elements.floor.value), status: form.elements.status.value }
      : { status: form.elements.status.value };
    await withBusy(form.querySelector("[type=submit]"), async () => {
      try {
        const saved = await (id ? api.updateRoom(id, body) : api.createRoom(body));
        toast(`Room ${saved.room_number} saved.`);
        roomDialog.close();
        loadBoard();
        loadTypes();
      } catch (err) {
        if (!showFieldErrors(form, err)) toast(err.message, { error: true });
      }
    });
  });
}
