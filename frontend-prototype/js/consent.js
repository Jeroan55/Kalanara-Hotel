/* =========================================================
   Cookie consent banner + Google Analytics 4 loader.
   File: consent.js

   - Nothing from Google loads until the visitor clicks "Accept".
   - "Decline" is as easy as "Accept" (same size, same place): a
     legal requirement in many countries, and simply fair.
   - Any element with [data-cookie-settings] reopens the banner.
   - Page-level events are declared in HTML, e.g. on a room page:
       <div hidden data-track="view_item" data-track-params='{...}'>
   ========================================================= */
import { CONSENT_KEY, readConsent, track } from "./analytics.js";

const measurementId = window.KALANARA?.ga4?.id ?? "";
const privacyUrl = window.KALANARA?.urls?.privacy ?? "privacy.html";
let banner = null;

if (/^G-[A-Z0-9]{4,}$/.test(measurementId)) {
  if (readConsent() === "granted") loadAnalytics();
  else if (readConsent() === null) showBanner();
  document.addEventListener("click", (event) => {
    if (event.target.closest("[data-cookie-settings]")) {
      event.preventDefault();
      showBanner();
    }
  });
  // Contact Form 7 fires this event after a successful submission
  document.addEventListener("wpcf7mailsent", () => track("generate_lead", { form: "contact" }));
} else {
  // No Measurement ID configured: no banner, no tracking, nothing to consent to
  document.querySelectorAll("[data-cookie-settings]").forEach((el) => { el.hidden = true; });
}

function save(choice) {
  try {
    window.localStorage.setItem(CONSENT_KEY, JSON.stringify({ choice, at: Date.now() }));
  } catch { /* storage blocked: the banner will simply show again next time */ }
}

function loadAnalytics() {
  if (window.gtag) return;
  window.dataLayer = window.dataLayer || [];
  window.gtag = function gtag() { window.dataLayer.push(arguments); }; // eslint-disable-line prefer-rest-params
  // Consent Mode v2: analytics allowed, all advertising features off
  window.gtag("consent", "default", {
    analytics_storage: "granted", ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied",
  });
  window.gtag("js", new Date());
  window.gtag("config", measurementId, { allow_google_signals: false, allow_ad_personalization_signals: false });
  // Events that happened while GA was still starting up
  (window.__kalanaraPending ?? []).splice(0).forEach(([event, params]) => window.gtag("event", event, params));

  const script = document.createElement("script");
  script.async = true;
  script.src = `https://www.googletagmanager.com/gtag/js?id=${encodeURIComponent(measurementId)}`;
  document.head.append(script);

  // Events declared in the page's HTML (e.g. view_item on a room page)
  document.querySelectorAll("[data-track]").forEach((el) => {
    try {
      track(el.dataset.track, JSON.parse(el.dataset.trackParams || "{}"));
    } catch { /* malformed params: skip rather than break the page */ }
  });
}

function removeAnalyticsCookies() {
  // GA4 cookies are _ga and _ga_<id>, set on the site's top domain
  const domainParts = window.location.hostname.split(".");
  const domains = ["", ...domainParts.map((_, i) => `.${domainParts.slice(i).join(".")}`)];
  document.cookie.split(";").map((c) => c.trim().split("=")[0]).filter((name) => /^_ga/.test(name)).forEach((name) => {
    domains.forEach((domain) => {
      document.cookie = `${name}=; Max-Age=0; path=/${domain ? `; domain=${domain}` : ""}`;
    });
  });
}

function choose(choice) {
  const wasGranted = readConsent() === "granted";
  save(choice);
  if (choice === "granted") {
    loadAnalytics();
  } else if (wasGranted) {
    window.gtag?.("consent", "update", { analytics_storage: "denied" });
    removeAnalyticsCookies();
  }
  hideBanner();
}

function showBanner() {
  if (banner) return;
  banner = document.createElement("section");
  banner.className = "consent";
  banner.setAttribute("aria-labelledby", "consent-title");
  // The template holds fixed text only; the one dynamic value (the link) is set below with .href
  banner.innerHTML = `
    <div class="consent__text">
      <h2 id="consent-title">Cookies on this site</h2>
      <p>We'd like to use Google Analytics cookies to understand how visitors use the website, for example which rooms are viewed most. We never share your name, email or booking details. <a data-privacy-link>Privacy policy</a></p>
    </div>
    <div class="consent__actions">
      <button class="btn btn--outline" type="button" data-consent="denied">Decline</button>
      <button class="btn btn--primary" type="button" data-consent="granted">Accept analytics</button>
    </div>`;
  banner.querySelector("[data-privacy-link]").href = privacyUrl;
  banner.addEventListener("click", (event) => {
    const button = event.target.closest("[data-consent]");
    if (button) choose(button.dataset.consent);
  });
  document.body.append(banner);
}

function hideBanner() {
  banner?.remove();
  banner = null;
}
