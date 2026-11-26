# Technical Decision Log

Short records of decisions that shape the architecture. Each one states the context, the decision and the trade-off. Interviewers often ask "why did you do it this way?", and this file is your answer sheet.

---

### ADR-001: WordPress renders the public website
- **Context:** The spec requires WordPress to manage homepage, rooms, blog and SEO, *and* requires hand-written HTML/CSS/JS.
- **Decision:** Build a custom WordPress block theme from static HTML prototypes. The booking widget is a vanilla-JS module that calls FastAPI.
- **Trade-off:** You must learn a little PHP and WordPress theme structure. In return, pages render on the server (good SEO), Yoast works normally, and editors use Gutenberg. A headless setup was rejected because it needs JS-rendered pages and duplicates routing and SEO work.

### ADR-002: Two databases (MariaDB for WordPress, PostgreSQL for reservations)
- **Context:** WordPress supports only MySQL/MariaDB. The spec requires PostgreSQL for reservations.
- **Decision:** Each system keeps its own database. They are linked by room-type `slug`, not by shared tables.
- **Trade-off:** There are two databases to back up. Each system stays independent, and neither can corrupt the other's data.

### ADR-003: Prevent overbooking with a PostgreSQL exclusion constraint
- **Context:** Two guests booking the last room at the same moment must not both succeed.
- **Decision:** Use `EXCLUDE USING gist (room_id WITH =, stay WITH &&) WHERE (is_active)` on `reservation_rooms`.
- **Alternatives considered:** application-only checks (have a race window); `SELECT … FOR UPDATE` locking (correct but easy to get wrong); `SERIALIZABLE` isolation (needs retry logic everywhere).
- **Trade-off:** Needs the `btree_gist` extension and a `daterange` column. In return, the database enforces correctness no matter how the API is called.

### ADR-004: `reservation_rooms` table for multi-room bookings
- **Context:** The booking form includes "number of rooms", but the spec's `reservations.room_id` holds only one room.
- **Decision:** `reservations` holds the booking (one reference). `reservation_rooms` assigns physical rooms to it.

### ADR-005: Pending reservations hold inventory
- **Decision:** `pending` and `confirmed` both block rooms; `cancelled` frees them.
- **Trade-off:** Abandoned pending requests block rooms until staff cancel them. Auto-expiry is listed as a known limitation.

### ADR-006: Cookie-based admin authentication, single origin
- **Decision:** A short-lived JWT is stored in an `httpOnly; Secure; SameSite=Strict` cookie. All apps sit behind one domain via the reverse proxy. Passwords are hashed with Argon2 (or bcrypt).
- **Trade-off:** Cookies need CSRF consideration. `SameSite=Strict` plus a same-origin check on state-changing requests covers this. A token in `localStorage` would be simpler but readable by any XSS.

### ADR-007: Admin dashboard in vanilla JS with no third-party libraries
- **Original plan:** Bootstrap 5 and Chart.js.
- **Decision (revised in Phase 5):** Static HTML pages with ES modules and the project's own CSS. Charts are plain HTML/CSS bars, and native `<dialog>` handles modals.
- **Why:** The staff area handles guests' personal data, so it loads **no code from other websites**. That shrinks the supply-chain risk and lets a strict Content-Security-Policy work (Phase 7). The needed charts are simple, and the brand styles already exist. Every chart also has a "Show as table" version for screen readers.
- **Trade-off:** There is more hand-written DOM and CSS code than with a framework. All page content is built with a small `h()` helper that inserts text safely, never `innerHTML`, so guest-typed text can't run as code.

### ADR-008: Caddy as reverse proxy (superseded by ADR-014)
- **Decision:** Use Caddy instead of Nginx + Certbot.
- **Reason:** Automatic HTTPS certificates and renewal with a ~20-line config. That means less to break, and it's easy to explain.

### ADR-009: Guests are identified by email
- **Decision:** Guests are unique on `lower(email)`. A public booking with an existing email reuses that guest but **does not overwrite** stored name or phone. Only staff can edit guest details.
- **Reason:** This enables reservation history, and an anonymous visitor cannot alter another guest's record.

### ADR-010: Windows development with Docker and LF line endings
- **Decision:** All services run in Docker Desktop. `.gitattributes` forces LF line endings.
- **Reason:** Files with Windows CRLF endings break shell scripts and entrypoints inside Linux containers.

### ADR-011: Classic PHP theme + Gutenberg content + a functionality plugin
- **Decision:** The `kalanara` theme is a classic theme. Its PHP templates were converted from the HTML prototype, and `theme.json` gives the block editor the brand palette and fonts. Page content is built in Gutenberg from core blocks that carry the prototype's CSS classes. Dynamic parts (room cards, offers, booking widgets) are shortcodes from the `kalanara-core` plugin.
- **Alternatives:** A full-site-editing block theme is more modern, but needs block-markup templates and offers less control over the booking pages. A page builder adds a heavy dependency.
- **Why:** The prototype markup is reused almost unchanged, it's the most common setup at agencies and hotels, and functionality survives a theme change because it lives in the plugin.

### ADR-012: Room facts come from the API, not WordPress fields
- **Decision:** WordPress Room posts hold marketing content only. Price, capacity, beds, size and amenities are fetched from the API and cached for 5 minutes.
- **Why:** There's one source of truth. A price changed in the staff dashboard can't disagree with the website.
- **Trade-off:** Room pages depend on the API for those facts. They still render without them, and the failure is cached briefly.

### ADR-013: Content-Security-Policy: enforced on the dashboard, report-only on WordPress
- **Decision:** The staff dashboard (only our own code) enforces a strict CSP. WordPress sends the same kind of policy in report-only mode.
- **Why:** WordPress plugins inject scripts we can't fully check without a running site. Report-only shows violations without risking a broken booking page. Enforce it once the console is clean (`docs/security.md`).

### ADR-014: Run locally; no public hosting
- **Decision:** The project runs on the developer's computer with Docker Compose and is presented through this GitHub repository: README, screenshots, a demo video and CI. There is no public server, so the reverse proxy from ADR-008 was not built.
- **Why:** Paid hosting isn't needed to show the work. A recording and a repository anyone can run with one `docker compose up` are what reviewers use. It also means no public login pages and no real guest data anywhere.
- **What deployment would add:** one reverse proxy (e.g. Caddy) with HTTPS in front of all three apps, pinned image versions, `APP_ENV=production` (secure cookies, startup refuses weak secrets), uvicorn `--proxy-headers`, `KALANARA_TRUSTED_PROXY=1`, the WordPress CSP switched to enforced, and a daily `backup.sh` cron job. The application code already supports all of these settings.
