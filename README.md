# Kalanara City Hotel: Website & Reservation System

> **Portfolio project.** Kalanara is a fictional hotel. This project was developed independently to demonstrate web development skills. It is not a commercial hotel deployment. All hotel information, rooms, prices and reservations are demonstration data, and no real payments are processed.

## 1. Project overview
A boutique hotel website with a custom reservation system. WordPress manages the hotel's content. A FastAPI + PostgreSQL backend handles room availability and bookings. Staff use an admin dashboard to manage reservations, rooms and guests.

## 2. Main features
_TODO (filled in as each phase is completed)_

## 3. Technology stack
| Layer | Technology |
|---|---|
| Public website | WordPress (custom block theme), HTML5, CSS3, JavaScript (ES6+) |
| Reservation API | Python, FastAPI, SQLAlchemy, Alembic |
| Databases | PostgreSQL (reservations), MariaDB (WordPress content) |
| Admin dashboard | HTML, Bootstrap 5, vanilla JavaScript, Chart.js |
| Infrastructure | Docker Compose, Caddy (reverse proxy + HTTPS) |
| SEO & analytics | Yoast SEO, Schema.org structured data, Google Analytics 4 |

## 4. Architecture
See [docs/architecture.md](docs/architecture.md) and the decision log in [docs/decisions.md](docs/decisions.md).
Hotel staff: see the [WordPress editor guide](docs/wordpress-editor-guide.md) for managing content and SEO.

## 5. Database ERD
See [docs/database.md](docs/database.md).

## 6. Installation
Requirements: Docker Desktop and Git.

```bash
git clone <this-repo> kalanara-hotel
cd kalanara-hotel
cp .env.example .env          # then set real passwords and secrets in .env
docker compose up --build     # starts PostgreSQL + the API

# in a second terminal, once the API is running:
docker compose exec api alembic upgrade head   # create/update the database tables
docker compose exec api python -m app.seed --demo-reservations   # demo rooms + sample bookings
docker compose exec api python -m app.create_admin                # first admin account (from .env)
```

- API health check: http://localhost:8000/api/health
- API documentation (Swagger UI): http://localhost:8000/api/docs
- Static website prototype: `cd frontend-prototype && python -m http.server 8080`, then http://localhost:8080
- Staff dashboard: `cd admin && python -m http.server 8081`, then http://localhost:8081/login.html
- **WordPress website** (after the setup command below): http://localhost:8888, admin at http://localhost:8888/wp-admin

```bash
# one-time WordPress setup: installs WordPress and plugins, creates pages, rooms, offers, articles and menus
docker compose run --rm wpcli sh /scripts/setup.sh
```

## 7. Environment configuration
Copy `.env.example` to `.env` and fill in the values. Never commit `.env`.

## 8. API documentation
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

## 9. Screenshots
_TODO (Phase 9)_

## 10. Demo credentials
Accounts are never created automatically. On a local install, create the admin from the `INITIAL_ADMIN_*` values in your `.env`:
```bash
docker compose exec api python -m app.create_admin
docker compose exec api python -m app.create_admin --username dewi --email dewi@example.com --role staff
```
Roles: **admin** (everything) and **staff** (reservations, guests, room status). The public demo's credentials are shared on request and are not stored in this repository.

## 11. Testing
Backend tests run inside the API container:
```bash
docker compose exec api pytest
```

## 12. Known limitations
- No real payment processing (simulated by design).
- Pending reservations do not expire automatically.
- A single base price per room type (no seasonal pricing).
