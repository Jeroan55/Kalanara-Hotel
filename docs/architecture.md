# Architecture

## System overview

```mermaid
flowchart TB
    visitor([Hotel visitor]) -- "localhost:8888" --> wp
    staff([Hotel staff]) -- "localhost:8081" --> admin

    wp["WordPress<br/>custom 'kalanara' theme<br/>+ kalanara-core plugin"]
    api["FastAPI<br/>reservations · availability · auth<br/>localhost:8000/api"]
    admin["Staff dashboard<br/>static HTML · vanilla JS"]

    wp --> mariadb[(MariaDB<br/>content)]
    api --> pg[(PostgreSQL<br/>reservations)]

    wp -- "room facts (server-side, cached 5 min)" --> api
    wp -. "booking widget JS (browser) calls /api" .-> api
    admin -. "fetch() with httpOnly session cookie" .-> api
    admin -. "room photos via WP REST API" .-> wp
    wp -. "GA4 (only after consent)" .-> ga[[Google Analytics 4]]
```

The project runs **locally** in Docker Compose (ADR-014). Each app has its own port, and the API allows exactly those origins through CORS. A public deployment would put one reverse proxy in front, described below.

## Responsibilities

| Component | Owns | Does **not** own |
|---|---|---|
| **WordPress** | Pages, blog, room marketing copy & photos, facilities, promotions, contact info, SEO metadata (Yoast) | Prices, capacity, availability, bookings |
| **FastAPI + PostgreSQL** | Room types (capacity, base price, size, beds), physical rooms, availability, reservations, guests, staff users | Marketing content |
| **Admin dashboard** | Staff UI only. No data of its own; everything goes through the API | — |

**Linking key:** a WordPress *Room* post with slug `deluxe-room` corresponds to `room_types.slug = 'deluxe-room'`. The room page template renders the WordPress content, and the booking widget fetches live price and availability for that slug from the API.

## Ports locally, one domain in production

Locally, WordPress (`:8888`), the dashboard (`:8081`) and the API (`:8000`) are separate origins, so the API's CORS allowlist names exactly those three, with credentials allowed only for them.

A public deployment (not part of this project, see ADR-014) would put all three behind one origin (`example.com`, `example.com/api`, `example.com/staff`) with a reverse proxy such as Caddy. Then:
- API calls are same-origin, so CORS can be switched off entirely.
- The session cookie also gets the `Secure` flag (already automatic when `APP_ENV=production`).
- There is one TLS certificate and one place for security headers.

The code is already written for that: the API's public address is a setting (`KALANARA_API_PUBLIC`), the cookie uses `Path=/api`, and the WordPress login limit can trust a proxy's `X-Forwarded-For` header (`KALANARA_TRUSTED_PROXY=1`).

## Main request flows

**Availability search (public)**
1. The visitor picks dates, guests and room type in the booking widget.
2. JS calls `GET /api/availability?check_in=…&check_out=…&guests=…&room_type=…`.
3. The service counts sellable rooms per type minus rooms with an active overlapping stay, then returns the types with free rooms, prices and totals.
4. The widget renders the results, and a GA4 `search_availability` event fires (no personal data).

**Reservation (public)**
1. JS posts the form to `POST /api/reservations`.
2. In one transaction, the API validates the request, finds or creates the guest, picks N free rooms, inserts the reservation and `reservation_rooms`, and commits.
3. If a concurrent booking took the same room, the exclusion constraint fires. The API retries with other free rooms, or returns `409` if none remain.
4. The response holds the booking reference, and the confirmation page displays it with status **Pending**. No payment is collected. The page states that this is a demo and that the hotel will confirm.

**Staff management**
Staff log in to the dashboard (`localhost:8081/login.html`). `POST /api/auth/login` sets the session cookie. Every admin endpoint checks the cookie and the user's role.

## Development environment

The project is developed on **Windows (PowerShell)**, and all services run in **Docker Desktop** as Linux containers. That avoids installing PostgreSQL, PHP or MariaDB on Windows. Tests run inside the API container (`docker compose exec api pytest`) and on every push to GitHub (`.github/workflows/ci.yml`).

## Repository layout

```
kalanara-hotel/
├── backend/                    FastAPI service
│   ├── app/
│   │   ├── main.py             app, middleware, security headers
│   │   ├── core/               config, auth, security, errors, rate limiting
│   │   ├── database/           session, base classes
│   │   ├── models/             user, guest, room (room type, room, amenity), reservation
│   │   ├── schemas/            Pydantic request/response models
│   │   ├── routers/            health, auth, rooms, availability, reservations, guests, admin
│   │   ├── services/           availability, booking, reservation admin, stats
│   │   ├── seed.py             demo rooms and reservations
│   │   └── create_admin.py     first staff account
│   ├── alembic/                database migrations
│   ├── tests/                  pytest suite (64 tests, real PostgreSQL)
│   ├── requirements*.txt
│   └── Dockerfile
├── frontend-prototype/         static HTML/CSS/JS design prototype (became the WP theme)
├── admin/                      staff dashboard (static HTML + ES modules)
├── wordpress/
│   ├── themes/kalanara/        classic PHP theme + theme.json + block patterns
│   ├── plugins/kalanara-core/  room/offer post types, shortcodes, API client, SEO, security
│   ├── content/                page and post content (block markup) used by setup
│   └── scripts/                setup.sh (WP-CLI), Contact Form 7 and Yoast setup
├── scripts/                    backup.sh, restore.sh
├── docs/                       architecture, database, decisions, security, SEO, analytics…
├── .github/workflows/ci.yml    tests and checks on every push
├── docker-compose.yml
├── .env.example
└── README.md
```

## How WordPress and the reservation system communicate

```mermaid
sequenceDiagram
    participant B as Visitor's browser
    participant WP as WordPress (PHP)
    participant API as FastAPI
    B->>WP: GET /rooms/deluxe-room/
    WP->>API: GET http://api:8000/api/rooms  (server-side, cached 5 min)
    API-->>WP: price, capacity, beds, size, amenities
    WP-->>B: HTML page = WordPress content + live facts
    B->>API: GET /api/availability?...  (JavaScript, live)
    B->>API: POST /api/reservations      (JavaScript)
```

| What | Owner | How the other side gets it |
|---|---|---|
| Room descriptions, photos, highlights, outlook | WordPress (Room posts) | Rendered by the theme; also `GET /wp-json/wp/v2/rooms` |
| Price, capacity, beds, size, amenities | API (staff dashboard) | WordPress calls `GET /api/rooms` server-side, cached for 5 minutes (`kalanara-core/includes/api-client.php`) |
| Availability and bookings | API | The visitor's browser calls the API directly with JavaScript (no caching: always live) |
| Pages, articles, offers, menus, contact details | WordPress | Not needed by the API |

- **Link between them:** the Room post's *Booking system* box stores the API room type slug (e.g. `deluxe-room`).
- **If the API is down:** room pages still render, without prices, and the failure is remembered for 60 seconds, so pages don't wait on a dead API. The booking widgets show a clear message.
- **After changing a price** in the staff dashboard, the website shows it within 5 minutes, or immediately via **Refresh booking data** in the WordPress admin bar.
- **Two addresses for one API:** PHP uses Docker's internal address (`KALANARA_API_INTERNAL`, `http://api:8000/api`); browsers use the public one (`KALANARA_API_PUBLIC`).
