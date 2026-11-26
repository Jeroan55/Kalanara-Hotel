/* =========================================================
   Contact form: validation, loading state, success/error message.
   File: frontend-prototype/js/contact-form.js

   Prototype: sending is SIMULATED. In Phase 6, Contact Form 7 in
   WordPress receives the message and validates it again on the
   server, because browser checks can always be bypassed.
   ========================================================= */

const form = document.querySelector("[data-contact-form]");

/* A practical email check: something@something.tld, no spaces.
   (The server does the strict check; this only catches typos.) */
const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

/* Each rule returns an error message, or "" when the value is fine. */
const rules = {
  name: (v) =>
    !v ? "Please enter your name."
    : v.length < 2 ? "Your name looks too short."
    : v.length > 80 ? "Please keep your name under 80 characters." : "",
  email: (v) =>
    !v ? "Please enter your email address."
    : !EMAIL_PATTERN.test(v) ? "Please enter a valid email address, like name@example.com." : "",
  phone: (v) =>
    v && !/^\+?[0-9\s\-()]{7,20}$/.test(v) ? "Please use digits, spaces, +, - or brackets only." : "",
  subject: (v) => (!v ? "Please choose what your message is about." : ""),
  message: (v) =>
    !v ? "Please write a message."
    : v.length < 10 ? "Please tell us a little more (at least 10 characters)."
    : v.length > 2000 ? "Please keep your message under 2,000 characters." : "",
  consent: (_, el) => (!el.checked ? "Please agree so we can use your details to reply." : ""),
};

if (form) {
  const status = document.querySelector("[data-form-status]");
  const submit = form.querySelector("[type=submit]");
  const message = form.elements.message;
  const counter = form.querySelector("[data-counter]");

  const fieldError = (el) => document.getElementById(`${el.id}-error`);

  function check(el) {
    const value = el.type === "checkbox" ? "" : el.value.trim();
    const error = rules[el.name]?.(value, el) ?? "";
    if (error) el.setAttribute("aria-invalid", "true");
    else el.removeAttribute("aria-invalid");
    const box = fieldError(el);
    if (box) box.textContent = error;
    return !error;
  }

  // Validate a field when the visitor leaves it ("blur"), not on every keystroke,
  // so they aren't told off while still typing. Once a field shows an error,
  // re-check it live so the message disappears as soon as it's fixed.
  Object.keys(rules).forEach((name) => {
    const el = form.elements[name];
    el.addEventListener("blur", () => check(el));
    el.addEventListener(el.type === "checkbox" ? "change" : "input", () => {
      if (el.getAttribute("aria-invalid") === "true") check(el);
    });
  });

  message.addEventListener("input", () => {
    counter.textContent = `${message.value.length} / 2000`;
  });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    status.hidden = true;

    const fields = Object.keys(rules).map((name) => form.elements[name]);
    const invalid = fields.filter((el) => !check(el));
    if (invalid.length) {
      invalid[0].focus();
      return;
    }

    // Honeypot: real people never see this field. If it's filled in, a bot
    // did it, so pretend everything worked and quietly drop the message.
    const isBot = form.elements.website.value !== "";

    setLoading(true);
    try {
      if (!isBot) await fakeSend(new FormData(form));
      form.reset();
      counter.textContent = "0 / 2000";
      showStatus("success", "Thank you, your message has been received. Our team usually replies within one working day. (Demo: no email was actually sent.)");
    } catch {
      showStatus("error", "Sorry, your message couldn't be sent. Please try again, or email stay@example.com.");
    } finally {
      setLoading(false);
    }
  });

  function setLoading(on) {
    submit.disabled = on;
    submit.setAttribute("aria-busy", String(on));
    submit.innerHTML = on ? '<span class="spinner" aria-hidden="true"></span> Sending…' : "Send message";
  }

  function showStatus(type, text) {
    status.className = `form-status${type === "error" ? " form-status--error" : ""}`;
    status.textContent = text;
    status.hidden = false;
    status.focus(); // moves screen readers to the result
  }

  /* Stand-in for a real network request. Add ?fail to the page URL
     to try the error state. */
  function fakeSend() {
    const shouldFail = new URLSearchParams(window.location.search).has("fail");
    return new Promise((resolve, reject) => {
      setTimeout(() => (shouldFail ? reject(new Error("Simulated failure")) : resolve()), 900);
    });
  }
}
