# Architecture

## System overview

```mermaid
flowchart TB
    visitor([Hotel visitor]) --> proxy
    staff([Hotel staff]) --> proxy

    proxy["Caddy reverse proxy<br/>HTTPS · security headers"]

    proxy -- "/ (all public pages)" --> wp["WordPress<br/>custom 'kalanara' theme<br/>+ kalanara-core plugin"]
    proxy -- "/api/*" --> api["FastAPI<br/>reservations · availability · auth"]
    proxy -- "/staff/*" --> admin["Admin dashboard<br/>static HTML · Bootstrap · vanilla JS"]

    wp --> mariadb[(MariaDB<br/>content)]
    api --> pg[(PostgreSQL<br/>reservations)]

    wp -. "booking widget JS (browser) calls /api" .-> api
    admin -. "fetch() with httpOnly session cookie" .-> api
    admin -. "room photos via WP REST API" .-> wp
    wp -. "GA4 (only after consent)" .-> ga[[Google Analytics 4]]
```

## Responsibilities

| Component | Owns | Does **not** own |
|---|---|---|
| **WordPress** | Pages, blog, room marketing copy & photos, facilities, promotions, contact info, SEO metadata (Yoast) | Prices, capacity, availability, bookings |
| **FastAPI + PostgreSQL** | Room types (capacity, base price, size, beds), physical rooms, availability, reservations, guests, staff users | Marketing content |
| **Admin dashboard** | Staff UI only. No data of its own; everything goes through the API | — |
| **Caddy** | TLS certificates (automatic HTTPS), routing, security headers, compression | Application logic |

**Linking key:** a WordPress *Room* post with slug `deluxe-room` corresponds to `room_types.slug = 'deluxe-room'`. The room page template renders the WordPress content, and the booking widget fetches live price and availability for that slug from the API.

## Why everything is on one domain

All three apps sit behind one origin (`example.com`, `example.com/api`, `example.com/staff`). As a result:
- The browser treats API calls as same-origin, so there is no CORS configuration to get wrong.
- Admin authentication can use an **httpOnly, Secure, SameSite=Strict cookie**. JavaScript cannot read the token, so an XSS bug cannot steal it.
- There is one TLS certificate and one place for security headers.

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
Staff log in at `/staff/`. `POST /api/auth/login` sets the session cookie. Every admin endpoint checks the cookie and the user's role.

## Development environment

The project is developed on **Windows (PowerShell)**, and all services run in **Docker Desktop** as Linux containers. That keeps dev and production identical and avoids installing PostgreSQL, PHP or MariaDB on Windows. Python is also installed locally for the editor, linting and running tests quickly.

## Repository layout

```
kalanara-hotel/
├── backend/                 FastAPI service (Phase 3)
│   ├── app/
│   │   ├── main.py
│   │   ├── core/            config.py, security.py
│   │   ├── database/        session.py, base.py
│   │   ├── models/          user, guest, room (room_type, room, amenity), reservation
│   │   ├── schemas/         Pydantic request/response models
│   │   ├── routers/         auth, rooms, availability, reservations, guests, dashboard
│   │   └── services/        availability_service.py, booking_service.py
│   ├── tests/
│   ├── alembic/
│   ├── requirements.txt
│   └── Dockerfile
├── frontend-prototype/      Static HTML/CSS/JS pages (Phase 2); become the WP theme in Phase 6
├── admin/                   Staff dashboard (Phase 5)
├── wordpress/
│   ├── themes/kalanara/     Custom block theme (Phase 6)
│   └── plugins/kalanara-core/  Room post type, booking widget block (Phase 6)
├── deploy/                  Caddyfile, backup scripts (Phases 7–8)
├── docs/                    architecture, database, decisions, brand, screenshots
├── docker-compose.yml       (Phase 3; grows each phase)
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
