/* =========================================================
   Small client for the Kalanara reservation API.
   File: frontend-prototype/js/api.js

   Every request goes through apiRequest(), so timeouts, network
   failures and the API's error format are handled in ONE place.
   Callers just use: try { await api.availability(...) } catch (err) { err.message }
   ========================================================= */
import { API_BASE } from "./config.js";

/** An error the UI can show directly. `code` comes from the API (e.g. "not_available"). */
export class ApiError extends Error {
  constructor(message, { status = 0, code = "unknown", details = [] } = {}) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
    this.details = details;
  }
}

export async function apiRequest(path, { method = "GET", params, body, timeoutMs = 10000 } = {}) {
  const url = new URL(API_BASE + path, window.location.href);
  Object.entries(params ?? {}).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== "") url.searchParams.set(key, value);
  });

  // Give up after timeoutMs instead of leaving the guest staring at a spinner
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);

  let response;
  try {
    response = await fetch(url, {
      method,
      headers: body ? { "Content-Type": "application/json" } : {},
      body: body ? JSON.stringify(body) : undefined,
      signal: controller.signal,
    });
  } catch (err) {
    throw new ApiError(
      "We couldn't reach the booking system. Please check your connection and try again.",
      { code: err.name === "AbortError" ? "timeout" : "network_error" }
    );
  } finally {
    clearTimeout(timer);
  }

  let data = null;
  try {
    data = await response.json();
  } catch {
    /* empty or non-JSON body: handled below */
  }

  if (!response.ok) {
    const error = data?.error ?? {};
    throw new ApiError(error.message || `Something went wrong (error ${response.status}).`, {
      status: response.status,
      code: error.code || "http_error",
      details: Array.isArray(error.details) ? error.details : [],
    });
  }
  return data;
}

export const api = {
  availability: (params) => apiRequest("/availability", { params }),
  createReservation: (body) => apiRequest("/reservations", { method: "POST", body }),
  lookupReservation: (reference, email) => apiRequest("/reservations/lookup", { params: { reference, email } }),
};
