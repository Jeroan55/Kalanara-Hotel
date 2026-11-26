# Kalanara City Hotel: Website & Reservation System

[![CI](https://github.com/Jeroan55/kalanara-hotel/actions/workflows/ci.yml/badge.svg)](https://github.com/Jeroan55/kalanara-hotel/actions/workflows/ci.yml)

A boutique hotel website with its own reservation system: **WordPress** for the content, a **FastAPI + PostgreSQL** API for availability and bookings, and a **staff dashboard** for the front desk. Everything runs with one `docker compose up`.

> **Portfolio project.** Kalanara is a fictional hotel. All hotel information, rooms, prices and reservations are demonstration data. No real payments are processed, and a booking request is never a commercial confirmation.

![Kalanara homepage](docs/screenshots/home.png)

<!-- DEMO VIDEO: on github.com, edit this file and drag the .mp4 here (see docs/screenshots/README.md) -->

**Read more:** [Case study](docs/case-study.md) · [Architecture](docs/architecture.md) · [Database](docs/database.md) · [Decision log](docs/decisions.md) · [Security](docs/security.md)

## Features

**For guests**
- Live availability search and prices for any dates, guests and room count
- Reservation request in three steps, with a booking reference and a lookup by reference + email
- Room pages, facilities, offers, articles and a contact form, all fast and mobile-first
- Cookie consent: Google Analytics loads only after the visitor accepts, and never receives personal data

**For hotel staff**
- Dashboard: arrivals, departures, occupancy and booked value at a glance, with accessible charts
- Reservations: search, filter, edit, and confirm / cancel / complete through a fixed set of status changes
- Guests with booking history; room types, prices and physical rooms (including maintenance status)
- Admin and staff roles, checked by the API on every request

**For editors (WordPress)**
- Pages, rooms, offers and articles edited in the block editor, with 10 ready-made Kalanara patterns
- Prices and capacity come from the reservation system, so the website can't show a stale price
- SEO with Yoast and Schema.org data (Hotel, HotelRoom, Offer); see the [editor guide](docs/wordpress-editor-guide.md)

**Under the hood**
- **No double bookings, enforced by the database:** a PostgreSQL exclusion constraint stops overlapping stays of the same room, even if two guests click at the same instant
- Argon2id passwords; session token in an httpOnly, SameSite=Strict cookie
- Rate limits on logins, bookings and lookups; security headers; an enforced Content-Security-Policy on the dashboard
- Backup and restore scripts with checksums
- 64 backend tests against a real PostgreSQL, run on every push by GitHub Actions

## Screenshots

| | |
|---|---|
| ![Room list with live prices](docs/screenshots/rooms.png) | ![Room detail with booking widget](docs/screenshots/room-detail.png) |
| **Rooms** with live prices from the API | **Room page** with the booking widget |
| ![Availability results and booking form](docs/screenshots/booking.png) | ![Booking confirmation](docs/screenshots/confirmation.png) |
| **Booking:** availability results and guest form | **Confirmation** with reference and Pending status |
| ![Staff dashboard overview](docs/screenshots/dashboard.png) | ![Reservation management](docs/screenshots/reservations.png) |
| **Staff dashboard** | **Reservations** |
| ![WordPress block editor with Kalanara patterns](docs/screenshots/wp-editor.png) | ![Swagger API documentation](docs/screenshots/api-docs.png) |
| **WordPress editor** with Kalanara patterns | **API documentation** (Swagger UI) |

<p align="center"><img src="docs/screenshots/mobile.png" alt="Kalanara on a phone" width="300"></p>

## Technology

| Layer | Technology |
|---|---|
| Public website | WordPress (classic PHP theme + `theme.json`, block patterns, `kalanara-core` plugin), HTML5, CSS3, JavaScript (ES modules) |
| Reservation API | Python 3.12, FastAPI, SQLAlchemy 2, Alembic, Pydantic |
| Databases | PostgreSQL 16 (reservations), MariaDB 11 (WordPress) |
| Staff dashboard | HTML, CSS, vanilla JavaScript; no third-party code |
| Infrastructure | Docker Compose, GitHub Actions |
| SEO & analytics | Yoast SEO, Schema.org JSON-LD, Google Analytics 4 with Consent Mode v2 |

## Architecture

```mermaid
flowchart LR
    visitor([Guest]) --> wp["WordPress<br/>theme + kalanara-core"]
    staff([Staff]) --> admin["Staff dashboard<br/>vanilla JS"]
    wp -- "room facts, cached 5 min" --> api["FastAPI<br/>availability · bookings · auth"]
    wp -. "booking widget (browser)" .-> api
    admin -. "httpOnly session cookie" .-> api
    wp --> maria[(MariaDB<br/>content)]
    api --> pg[(PostgreSQL<br/>reservations)]
```

WordPress owns the words and photos; the API owns prices, capacity, availability and bookings. They're linked by the room type's slug (e.g. `deluxe-room`). Details in [docs/architecture.md](docs/architecture.md), and the reasoning behind each choice in the [decision log](docs/decisions.md).

## Run it locally

**Requirements:** Docker Desktop, Git, and Python (only to serve the static dashboard and prototype).

```bash
git clone https://github.com/Jeroan55/kalanara-hotel.git
cd kalanara-hotel
cp .env.example .env           # then replace every "change-me" in .env
docker compose up -d --build   # PostgreSQL, API, MariaDB, WordPress

docker compose exec api alembic upgrade head                      # create the tables
docker compose exec api python -m app.seed --demo-reservations    # demo rooms + bookings
docker compose exec api python -m app.create_admin                # first staff account (from .env)
docker compose run --rm wpcli sh /scripts/setup.sh                # WordPress: plugins, pages, rooms, menus
```

| What | Address |
|---|---|
| Website (WordPress) | http://localhost:8888 (editor: `/wp-admin`) |
| Staff dashboard | `cd admin && python -m http.server 8081`, then http://localhost:8081/login.html |
| API documentation | http://localhost:8000/api/docs |
| Static design prototype | `cd frontend-prototype && python -m http.server 8080`, then http://localhost:8080 |

All ports listen on `127.0.0.1` only. The project is meant to run locally and isn't publicly hosted ([ADR-014](docs/decisions.md)).

**Environment:** every setting is documented in [`.env.example`](.env.example). `.env` holds your passwords and is git-ignored. Never commit it.

## Tests

```bash
docker compose exec api pytest      # 64 tests against the real PostgreSQL
```
The same tests, plus PHP and shell syntax checks, run on GitHub for every push ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)). Tests run inside a transaction that's rolled back, so they never change your data.

## Backups

```bash
bash scripts/backup.sh                              # both databases + uploads -> backups/<date_time>/
bash scripts/restore.sh backups/2026-11-27_013000   # restore (asks for confirmation)
```
On Windows, run these in **Git Bash**. Backups are git-ignored; copy them somewhere safe.

## API
Interactive documentation (Swagger UI): http://localhost:8000/api/docs

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| GET | `/api/health` | Public | API and database status |
| GET | `/api/rooms` | Public | List room types with amenities and prices |
| GET | `/api/rooms/{id or slug}` | Public | One room type |
| GET | `/api/availability?check_in=&check_out=&guests=&rooms=&room_type=` | Public | Free rooms and total price for a stay |
| POST | `/api/reservations` | Public | Request a reservation (status `pending`) |
| GET | `/api/reservations/lookup?reference=&email=` | Public | Find a booking by reference and email |

**Staff endpoints** (login required; the session is an httpOnly cookie):

| Method | Endpoint | Role | Purpose |
|---|---|---|---|
| POST | `/api/auth/login` · `/api/auth/logout` | – | Start / end a staff session |
| GET | `/api/auth/me` | staff | The logged-in user |
| GET | `/api/reservations?status=&check_in_from=&check_in_to=&q=&sort=&limit=&offset=` | staff | Search and filter reservations |
| GET · PUT | `/api/reservations/{id}` | staff | View / edit guest count and requests |
| PATCH | `/api/reservations/{id}/status` | staff | Confirm, cancel or complete |
| DELETE | `/api/reservations/{id}` | admin | Remove test or duplicate data |
| GET · PUT | `/api/guests` · `/api/guests/{id}` | staff | Search guests, view history, correct details |
| POST · PUT · DELETE | `/api/rooms` · `/api/rooms/{id}` | admin | Create, edit, deactivate room types and prices |
| GET | `/api/admin/room-types` | staff | All room types incl. inactive, with room counts |
| GET · POST · PATCH | `/api/admin/rooms` · `/api/admin/rooms/{id}` | staff/admin | Physical rooms and their status |
| GET | `/api/admin/stats` | staff | Dashboard numbers and charts |

All errors share one format:
```json
{"error": {"code": "not_available", "message": "Sorry, there aren't enough Deluxe Rooms left for those dates.", "details": []}}
```

## Demo accounts
Accounts are never created automatically. On a local install, create the admin from the `INITIAL_ADMIN_*` values in your `.env`:
```bash
docker compose exec api python -m app.create_admin
docker compose exec api python -m app.create_admin --username dewi --email dewi@example.com --role staff
```
Roles: **admin** (everything) and **staff** (reservations, guests, room status). No passwords are stored in this repository.

## Project structure

```
backend/              FastAPI app, Alembic migrations, tests
admin/                staff dashboard
wordpress/            theme, plugin, page content, setup scripts
frontend-prototype/   static design prototype the theme was built from
scripts/              backup and restore
docs/                 architecture, database, decisions, security, SEO, analytics, case study
```

## Documentation

| Document | What's in it |
|---|---|
| [Case study](docs/case-study.md) | The problem, key decisions, hardest problems, results |
| [Architecture](docs/architecture.md) | Components, request flows, how WordPress and the API talk |
| [Database](docs/database.md) | ERD, constraints, the overbooking guard, business rules |
| [Decision log](docs/decisions.md) | ADR-001 to ADR-014: what was decided, alternatives, trade-offs |
| [Security](docs/security.md) | Each security requirement and where it's implemented |
| [SEO](docs/seo.md) · [Analytics](docs/analytics.md) | Technical SEO; GA4 events and privacy |
| [Brand](docs/brand.md) | Colours with contrast ratios, typography |
| [WordPress editor guide](docs/wordpress-editor-guide.md) | For hotel staff: editing content and SEO |
| [Image credits](docs/image-credits.md) | Photo sources and licences |

## Known limitations
- No real payment processing (by design).
- Pending reservations don't expire automatically.
- One base price per room type (no seasonal pricing).
- Rate-limit counters live in memory, which suits a single API container.
- Runs locally only; deployment steps are described in [ADR-014](docs/decisions.md).

## Licence
Code: [MIT](LICENSE). Photos keep their own licences ([image credits](docs/image-credits.md)); fonts are under the SIL Open Font License.
# Kalanara-Hotel
Hotel website portfolio project. Utilized HTML5, CSS3, JavaScript, WordPress Content Management System (CMS), PostgreSQL, and SEO.
