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
docker compose exec api python -m app.seed     # load demo room types and 48 rooms
```

- API health check: http://localhost:8000/api/health
- API documentation (Swagger UI): http://localhost:8000/api/docs
- Static website prototype: `cd frontend-prototype && python -m http.server 8080`, then http://localhost:8080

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

Staff endpoints (room management, reservation list and status changes) arrive in Phase 5 behind authentication.

All errors share one format:
```json
{"error": {"code": "not_available", "message": "Sorry, there aren't enough Deluxe Rooms left for those dates.", "details": []}}
```

## 9. Screenshots
_TODO (Phase 9)_

## 10. Demo credentials
_TODO (Phase 5): demo-only credentials for a local install; never real ones._

## 11. Testing
Backend tests run inside the API container:
```bash
docker compose exec api pytest
```

## 12. Known limitations
- No real payment processing (simulated by design).
- Pending reservations do not expire automatically.
- A single base price per room type (no seasonal pricing).
