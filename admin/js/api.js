/* =========================================================
   API client for the staff dashboard.
   File: admin/js/api.js

   Differences from the public site's client:
   - credentials: "include" sends the httpOnly session cookie
   - a 401 (not logged in / session expired) sends staff to the login page
   ========================================================= */

// Same host name as the page (localhost vs 127.0.0.1 matters for cookies), API on port 8000.
// In production the dashboard and API share one domain, so "/api" is enough.
const isLocal = ["localhost", "127.0.0.1"].includes(window.location.hostname);
export const API_BASE = window.KALANARA_API_BASE
  ?? (isLocal ? `${window.location.protocol}//${window.location.hostname}:8000/api` : "/api");

// The WordPress site (for room photos and edit links). Locally on port 8888;
// in production the same domain as the dashboard.
export const WP_BASE = window.KALANARA_WP_BASE
  ?? (isLocal ? `${window.location.protocol}//${window.location.hostname}:8888` : "");

/**
 * Room pages from the WordPress REST API (/wp-json/wp/v2/rooms), keyed by the
 * booking-system slug they're linked to. Public data, so no cookies are sent.
 * Returns an empty Map if WordPress can't be reached: photos are a nice-to-have.
 */
export async function fetchWordPressRooms() {
  const rooms = new Map();
  try {
    const response = await fetch(`${WP_BASE}/wp-json/wp/v2/rooms?per_page=50&_embed=wp:featuredmedia`, {
      credentials: "omit",
      signal: AbortSignal.timeout(5000),
    });
    if (!response.ok) return rooms;
    for (const post of await response.json()) {
      const media = post._embedded?.["wp:featuredmedia"]?.[0];
      const thumb = media?.media_details?.sizes?.thumbnail?.source_url ?? media?.source_url;
      const slug = post.meta?.kalanara_api_slug || post.slug;
      const safe = (url) => (/^https?:\/\//.test(url ?? "") ? url : null); // only http(s) links
      rooms.set(slug, {
        thumb: safe(thumb),
        view: safe(post.link),
        edit: `${WP_BASE}/wp-admin/post.php?post=${Number(post.id)}&action=edit`,
      });
    }
  } catch {
    /* WordPress offline: the dashboard works without photos */
  }
  return rooms;
}

export class ApiError extends Error {
  constructor(message, { status = 0, code = "unknown", details = [] } = {}) {
    super(message);
    this.name = "ApiError";
    Object.assign(this, { status, code, details });
  }
}

export async function request(path, { method = "GET", params, body, redirectOn401 = true } = {}) {
  const url = new URL(API_BASE + path, window.location.href);
  Object.entries(params ?? {}).forEach(([k, v]) => {
    if (v !== undefined && v !== null && v !== "") url.searchParams.set(k, v);
  });

  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 15000);
  let response;
  try {
    response = await fetch(url, {
      method,
      credentials: "include",
      headers: body ? { "Content-Type": "application/json" } : {},
      body: body ? JSON.stringify(body) : undefined,
      signal: controller.signal,
    });
  } catch {
    throw new ApiError("Can't reach the server. Check that the API is running and try again.", { code: "network_error" });
  } finally {
    clearTimeout(timer);
  }

  if (response.status === 401 && redirectOn401) {
    const next = window.location.pathname.split("/").pop() + window.location.search;
    window.location.assign(`login.html?next=${encodeURIComponent(next)}`);
    return new Promise(() => {}); // stop here; the page is navigating away
  }

  if (response.status === 204) return null;
  let data = null;
  try { data = await response.json(); } catch { /* no body */ }
  if (!response.ok) {
    const e = data?.error ?? {};
    throw new ApiError(e.message || `Request failed (${response.status}).`, {
      status: response.status, code: e.code || "http_error", details: e.details || [],
    });
  }
  return data;
}

export const api = {
  login: (username, password) => request("/auth/login", { method: "POST", body: { username, password }, redirectOn401: false }),
  logout: () => request("/auth/logout", { method: "POST", redirectOn401: false }),
  me: () => request("/auth/me"),
  stats: () => request("/admin/stats"),

  reservations: (params) => request("/reservations", { params }),
  reservation: (id) => request(`/reservations/${id}`),
  updateReservation: (id, body) => request(`/reservations/${id}`, { method: "PUT", body }),
  setStatus: (id, status) => request(`/reservations/${id}/status`, { method: "PATCH", body: { status } }),
  deleteReservation: (id) => request(`/reservations/${id}`, { method: "DELETE" }),

  guests: (params) => request("/guests", { params }),
  guest: (id) => request(`/guests/${id}`),
  updateGuest: (id, body) => request(`/guests/${id}`, { method: "PUT", body }),

  roomTypes: () => request("/admin/room-types"),
  createRoomType: (body) => request("/rooms", { method: "POST", body }),
  updateRoomType: (id, body) => request(`/rooms/${id}`, { method: "PUT", body }),
  deactivateRoomType: (id) => request(`/rooms/${id}`, { method: "DELETE" }),
  rooms: (params) => request("/admin/rooms", { params }),
  createRoom: (body) => request("/admin/rooms", { method: "POST", body }),
  updateRoom: (id, body) => request(`/admin/rooms/${id}`, { method: "PATCH", body }),
};
