/* =========================================================
   Privacy-safe analytics helper (Google Analytics 4).
   File: analytics.js (prototype: frontend-prototype/js/, WordPress: kalanara-core/assets/js/)

   track() does NOTHING unless the visitor accepted analytics cookies
   (consent.js then loads GA4 and defines window.gtag). Events are
   dropped, not queued, before consent.

   RULE: never send personal data. No names, emails, phone numbers,
   booking references or free text typed by guests. Only room types,
   nights, guest counts, prices and similar facts.
   ========================================================= */
export const CONSENT_KEY = "kalanara-consent";
const CONSENT_MAX_AGE_DAYS = 180; // ask again after ~6 months

/** "granted", "denied", or null (not asked yet / expired / storage blocked). */
export function readConsent() {
  try {
    const saved = JSON.parse(window.localStorage.getItem(CONSENT_KEY));
    const ageDays = (Date.now() - saved.at) / 86_400_000;
    return ageDays < CONSENT_MAX_AGE_DAYS && ["granted", "denied"].includes(saved.choice) ? saved.choice : null;
  } catch {
    return null;
  }
}

export function track(event, params = {}) {
  if (readConsent() !== "granted") return; // no consent: drop the event
  if (typeof window.gtag === "function") {
    window.gtag("event", event, params);
  } else {
    // Consent given, but consent.js hasn't set up GA yet (scripts load in parallel):
    // hold the event; consent.js sends it as soon as GA is ready.
    (window.__kalanaraPending ||= []).push([event, params]);
  }
}

/** Whole days from today until a "YYYY-MM-DD" date (how far ahead people book). */
export function daysAhead(isoDate) {
  const [y, m, d] = isoDate.split("-").map(Number);
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  return Math.round((new Date(y, m - 1, d) - today) / 86_400_000);
}
