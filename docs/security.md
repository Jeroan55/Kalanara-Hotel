# Security

How each item in the project specification (section 12) is implemented, and why.

"Tested" means one of two things: **automated tests** in `backend/tests/` (run with `pytest` and on every push), or **checks run during development**: browser tests with Playwright, backup and restore runs, and WordPress security functions checked against a stubbed WordPress. Those development checks aren't part of the repository.

| Requirement | Implementation | Where |
|---|---|---|
| **HTTPS in deployment** | Not applicable locally: the project isn't publicly hosted (ADR-014). In a deployment, a reverse proxy such as Caddy provides automatic HTTPS, and the session cookie is already marked `Secure` when `APP_ENV=production`. | `core/security.py`, ADR-014 |
| **Secure password hashing** | Staff: **Argon2id** (memory-hard, resistant to GPU cracking). WordPress: its own bcrypt-based hashing. | `backend/app/core/security.py` |
| **Authentication** | Signed JWT in an **httpOnly, SameSite=Strict, Path=/api** cookie: JavaScript can't read it, other sites can't trigger it. Expires after 8 hours; disabled accounts are locked out immediately. | `core/security.py`, `core/auth.py` |
| **Authorization / roles** | `admin` vs `staff`, checked on **every** API request (403). Hiding buttons in the dashboard is only cosmetic. | `core/auth.py`, tests in `test_auth.py` |
| **Input validation** | Every request is validated by Pydantic schemas (types, lengths, formats, email). Business rules (dates, capacity, status changes) are in services. The **database** enforces them again (CHECK and exclusion constraints). | `schemas/`, `services/`, migration `0001` |
| **SQL injection** | All queries go through SQLAlchemy with bound parameters; no SQL is built from strings. Search uses `icontains(..., autoescape=True)`, so `%` and `_` are searched literally. | `services/` |
| **XSS** | API: JSON only, with `Content-Security-Policy: default-src 'none'`. Frontend: guest-typed text is inserted with `textContent` / the `h()` helper, never `innerHTML`. WordPress: every output is escaped (`esc_html`, `esc_attr`, `esc_url`); JSON-LD uses `JSON_HEX_TAG`. Tested with `<script>` and `onerror=` payloads. | `admin/js/ui.js`, `render.php` |
| **CSRF** | API: SameSite=Strict cookie plus a CORS allowlist. WordPress: nonces on every editor form and admin action. | `main.py`, `meta-boxes.php` |
| **Secure HTTP headers** | API: `nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, CSP, `Cache-Control: no-store` on private data, no server header. WordPress: `nosniff`, `SAMEORIGIN`, `Referrer-Policy`, `Permissions-Policy`, CSP (report-only, see below). Dashboard: **enforced** CSP. | `main.py`, `security.php`, `admin/*.html` |
| **Secrets management** | All secrets in `.env` (git-ignored); `.env.example` has placeholders only. The app **refuses to start in production** with placeholder or short secrets. Backup scripts never handle passwords. | `core/config.py`, `.gitignore` |
| **Restricted admin access** | Staff dashboard: login required, roles. WordPress: login limit, file editing disabled (`DISALLOW_FILE_EDIT`), XML-RPC off, usernames hidden. All ports listen on `127.0.0.1` only, so other devices on your network can't reach them. | `security.php`, `docker-compose.yml` |
| **Rate limiting** | API: 5 wrong passwords per user+IP / 15 min, 20 login attempts per IP / 15 min, 10 bookings per IP / 10 min, 30 lookups per IP / 10 min → `429` + `Retry-After`. WordPress: 5 failed logins per IP / 15 min. | `core/rate_limit.py`, `security.php`, `test_security.py` |
| **Secure error handling** | One error format; internal details (stack traces, SQL, hostnames) go to the server log only. Tested: the health check doesn't leak the database host. | `core/errors.py`, `test_health.py` |
| **Database backups** | `scripts/backup.sh`: both databases + uploads, verified, checksummed, newest 14 kept. `scripts/restore.sh` checks the checksums first and asks for confirmation. Tested: backup → delete → restore, tampered-file detection, failed-backup cleanup. | `scripts/` |

## Decisions and trade-offs

**Rate limits are kept in memory.** That's right for one API container. With several containers, each would count separately, so the counters would move to Redis. Behind a reverse proxy, uvicorn would run with `--proxy-headers` so limits apply to the visitor's real IP, not the proxy's.

**The login limit counts failures per username *and* address.** Counting per username alone would let an attacker lock a real member of staff out on purpose by failing their login. Counting per address alone would let one attacker spread guesses across many accounts. Using both, plus a looser overall per-address cap, covers both cases.

**WordPress's Content-Security-Policy is report-only for now.** Plugins (Contact Form 7, Yoast) add their own scripts, which can't be fully checked without a running site. A report-only policy shows every violation in the browser console without breaking anything. Once the console is clean on all pages, change the header name in `security.php` from `Content-Security-Policy-Report-Only` to `Content-Security-Policy`. The staff dashboard contains only our own code, so its policy is **enforced** from the start, and a test confirms that injected scripts are refused.

**`X-Forwarded-For` is only trusted when configured.** Anyone can send that header. WordPress uses it only with `KALANARA_TRUSTED_PROXY=1` (for a deployment where a reverse proxy is the only way in), and then takes the **last** address, the one the proxy added, not the first, which an attacker controls. A test checks that a forged first entry is ignored.

**No real personal data in analytics.** See `docs/analytics.md`. A test fills in a booking and checks that the name, email, phone and request text never reach analytics.

## Routine tasks

| When | Task |
|---|---|
| Before big changes, or daily if the data matters | `bash scripts/backup.sh` (Git Bash on Windows) |
| Monthly | **Test a restore** (a backup that's never been restored is a hope, not a backup). Update WordPress, plugins and Docker images (`docker compose pull`). |
| After staff changes | Disable leavers' accounts in both the staff dashboard and WordPress |
| If a secret may have leaked | Change it in `.env` and restart. Changing `API_SECRET_KEY` logs everyone out. |
