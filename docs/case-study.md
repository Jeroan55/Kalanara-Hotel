# Case study: Kalanara City Hotel

A website and reservation system for a fictional boutique hotel in Jakarta. Portfolio project; all data is demonstration data and no payments are processed.

## The problem
Small hotels usually have two disconnected tools: a marketing website that staff can edit, and a booking engine bought from someone else. Prices and room details get out of sync, and the booking engine looks nothing like the brand.

The goal was one system where:
- **marketing staff** edit pages, rooms, offers and articles in WordPress without a developer,
- **guests** check live availability and request a booking on the hotel's own site,
- **front-desk staff** manage reservations, guests and rooms in a dashboard,
- and the same room **can never be booked twice** for the same night.

## The solution
| Part | Built with | Role |
|---|---|---|
| Public website | WordPress, custom PHP theme, `kalanara-core` plugin | Content, SEO, booking widgets |
| Reservation API | FastAPI, SQLAlchemy, Alembic, PostgreSQL | Rooms, availability, bookings, staff login |
| Staff dashboard | HTML, CSS, vanilla JavaScript (ES modules) | Reservations, guests, rooms, statistics |
| Everything | Docker Compose, GitHub Actions | One command to run, tests on every push |

I started with a static HTML/CSS prototype to settle the design (a dark, warm palette with Cormorant Garamond and Jost), then turned it into the WordPress theme, so the design was decided before any CMS work.

## Key decisions

**1. One source of truth for every fact.** WordPress owns words and photos; the API owns prices, capacity and availability. Room pages fetch the facts from the API on the server, cached for five minutes. A price changed in the staff dashboard can't disagree with the website. *(ADR-012)*

**2. The database prevents overbooking, not just the code.** Checking "is the room free?" and then inserting a booking leaves a gap in which two guests can take the same room. I closed it with a PostgreSQL **exclusion constraint**: no two active bookings of one room may have overlapping date ranges. Even a bug in the application can't break that rule. Rooms are picked with `SELECT … FOR UPDATE SKIP LOCKED`, and the API retries with another free room if the constraint fires. A test fires simultaneous bookings at the last room: exactly one succeeds. *(ADR-003)*

**3. Staff sessions JavaScript can't steal.** The login token sits in an httpOnly, SameSite=Strict cookie, so even an XSS bug couldn't read it. Passwords are hashed with Argon2id, and roles (admin and staff) are checked on every request on the server. *(ADR-006)*

**4. No third-party code where guest data lives.** The dashboard uses no frameworks or CDNs, which allows a strict, **enforced** Content-Security-Policy: only the dashboard's own scripts can run. *(ADR-007, ADR-013)*

**5. Analytics with privacy by design.** Google Analytics loads only after the visitor accepts cookies. Booking events carry dates, room type and price, never names, emails or phone numbers; a browser test during development checked that. *(docs/analytics.md)*

## Hardest problems
- **Two databases, one meaning.** WordPress (MariaDB) and the API (PostgreSQL) are linked only by a room-type slug. I documented which system owns which field, and made room pages still render, without prices, if the API is down.
- **Race conditions in unexpected places.** Stress tests found a rate limiter that let extra requests through when they arrived at the same moment, and a backup script that could delete a good backup when two runs started in the same second. Both were fixed and are covered by tests.
- **Making WordPress editable without breaking the design.** Pages are built from core Gutenberg blocks that carry the prototype's CSS classes, plus ten block patterns, so editors can add a section that already looks right.

## Testing
- **64 automated backend tests** against a real PostgreSQL: availability rules, booking validation, concurrent booking, authentication and roles, rate limits, security headers, and error format. They run on every push with GitHub Actions.
- **Browser checks** during development (Playwright, against mock APIs) for the booking flow, dashboard, consent banner, analytics events, XSS payloads and the dashboard's security policy. These were development tools and aren't part of the repository.
- **Backup and restore** tested end to end: back up, delete, restore, and detect a tampered file.

## Results
- Guests can search, book and see a booking reference in three steps; staff confirm it from the dashboard.
- Editors manage pages, rooms, offers and SEO without touching code (`docs/wordpress-editor-guide.md`).
- Security measures are mapped one by one to the project's requirements in `docs/security.md`.

## What I'd do next
- **Deploy it:** one reverse proxy with HTTPS in front of all three apps. The code already supports this through settings (ADR-014).
- **Expire unpaid pending bookings** automatically, so they stop holding rooms.
- **Seasonal pricing** and a real payment provider, in test mode.
- Move rate-limit counters to Redis if the API ever runs as more than one container.
