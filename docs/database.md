# Database Design (PostgreSQL)

The reservation system owns this database. WordPress uses its own MariaDB database (see `architecture.md`).

## Entity-Relationship Diagram

GitHub renders this Mermaid block as a diagram.

```mermaid
erDiagram
    USERS {
        bigint id PK
        varchar username UK
        varchar email UK
        varchar hashed_password
        user_role role "admin | staff"
        boolean is_active
        timestamptz created_at
    }
    GUESTS {
        bigint id PK
        varchar full_name
        varchar email UK "stored lower-case"
        varchar phone
        timestamptz created_at
    }
    ROOM_TYPES {
        bigint id PK
        varchar slug UK "links to WordPress room page"
        varchar name UK
        text description
        smallint capacity
        varchar bed_configuration
        numeric room_size_sqm
        numeric base_price
        boolean is_active
        timestamptz created_at
        timestamptz updated_at
    }
    AMENITIES {
        bigint id PK
        varchar name UK
    }
    ROOM_TYPE_AMENITIES {
        bigint room_type_id PK, FK
        bigint amenity_id PK, FK
    }
    ROOMS {
        bigint id PK
        bigint room_type_id FK
        varchar room_number UK
        smallint floor
        room_status status "available | maintenance | out_of_service"
        timestamptz created_at
    }
    RESERVATIONS {
        bigint id PK
        varchar booking_reference UK
        bigint guest_id FK
        bigint room_type_id FK
        date check_in
        date check_out
        smallint number_of_guests
        smallint number_of_rooms
        numeric total_price
        reservation_status status
        varchar special_requests
        timestamptz created_at
        timestamptz updated_at
    }
    RESERVATION_ROOMS {
        bigint id PK
        bigint reservation_id FK
        bigint room_id FK
        daterange stay "[check_in, check_out)"
        numeric nightly_rate
        boolean is_active
    }

    GUESTS ||--o{ RESERVATIONS : makes
    ROOM_TYPES ||--o{ ROOMS : "has inventory"
    ROOM_TYPES ||--o{ RESERVATIONS : "booked as"
    ROOM_TYPES ||--o{ ROOM_TYPE_AMENITIES : offers
    AMENITIES ||--o{ ROOM_TYPE_AMENITIES : "offered by"
    RESERVATIONS ||--|{ RESERVATION_ROOMS : "assigns"
    ROOMS ||--o{ RESERVATION_ROOMS : "occupied by"
```

## Constraints and indexes

| Table | Constraint / index | Why |
|---|---|---|
| users | `UNIQUE(username)`, `UNIQUE(email)` | Login identity |
| guests | `UNIQUE(email)` + `CHECK (email = lower(email))` | One record per guest, so reservation history works. The API lower-cases emails before saving. |
| room_types | `UNIQUE(slug)`, `UNIQUE(name)`; `CHECK capacity BETWEEN 1 AND 10`; `CHECK base_price >= 0`; `CHECK room_size_sqm > 0` | Valid inventory data |
| rooms | `UNIQUE(room_number)`; FK `room_type_id` `ON DELETE RESTRICT`; index on `room_type_id` | A room type that still has rooms cannot be deleted |
| reservations | `UNIQUE(booking_reference)`; `CHECK check_out > check_in`; `CHECK number_of_guests > 0`; `CHECK number_of_rooms > 0`; `CHECK total_price >= 0`; indexes on `status`, `check_in`, `guest_id` | Spec section 5.1 rules, plus fast dashboard filters |
| reservation_rooms | `UNIQUE(reservation_id, room_id)`; **exclusion constraint** (below) | Database-level overbooking guard |

### The overbooking guard

```sql
CREATE EXTENSION IF NOT EXISTS btree_gist;

ALTER TABLE reservation_rooms
  ADD CONSTRAINT no_overlapping_stays
  EXCLUDE USING gist (room_id WITH =, stay WITH &&)
  WHERE (is_active);
```

In plain English: *no two active rows may have the same room and overlapping stays.* PostgreSQL enforces this atomically. Two simultaneous requests for the last free room therefore cannot both succeed: one transaction commits and the other gets an exclusion violation. The API translates that error into `409 Conflict`. Application-level checks still run first so guests get friendly messages, but the database is the final authority.

## Status columns
Statuses and roles are stored as `VARCHAR` plus a `CHECK` constraint, not as native PostgreSQL `ENUM` types. Adding a new value later is then a one-line migration, instead of an awkward `ALTER TYPE`. The allowed values live in `backend/app/models/enums.py`.

## Business rules

- **Stay interval:** half-open `[check_in, check_out)`. Two stays overlap when `a.check_in < b.check_out AND b.check_in < a.check_out`. A check-out and a check-in on the same day do **not** conflict.
- **Dates** are `DATE` values in hotel-local time (Asia/Jakarta), not timestamps.
- **Nights** = `check_out - check_in`.
- **Price** = `nightly_rate × nights × number_of_rooms`, always calculated on the server. The rate is copied into `reservation_rooms.nightly_rate`, so a later price change doesn't alter existing bookings.
- **Capacity:** `number_of_guests <= room_type.capacity × number_of_rooms`.
- **Sellable rooms** = rooms of the type where `status = 'available'`. `rooms.status` is operational state only; occupancy is always *calculated* from reservations.
- **Inventory holds:** `pending` and `confirmed` reservations hold rooms (`is_active = true`). `cancelled` sets `is_active = false` in the same transaction, which frees the rooms.
- **Status transitions:**

  ```
  pending ──► confirmed ──► completed
     │            │
     └────────────┴──► cancelled
  ```
  Any other transition is rejected with `409`. `completed` is only allowed once `check_out <= today`.
- **Booking reference:** `KLN-` followed by 6 characters from `ABCDEFGHJKMNPQRSTUVWXYZ23456789`. Characters easily confused (0/O, 1/I/L) are excluded. The reference is generated with Python's `secrets` module and retried on the rare unique-constraint collision.
- **Public lookup** of a reservation requires **reference + email**, so people cannot browse other guests' bookings by guessing references.

## Deviations from the master specification

| Spec | This design | Reason |
|---|---|---|
| `reservations.room_id` | Moved to `reservation_rooms` | The booking form allows several rooms under one booking reference |
| `room_types.amenities` | `amenities` + `room_type_amenities` tables | Keeps the schema normalised; amenities are reusable and filterable |
| — | Added `slug`, `bed_configuration`, `is_active` to `room_types` | Needed to link to WordPress and for the room-listing requirements |
| — | Added `room_type_id`, `number_of_rooms` to `reservations` | Records what the guest requested |
| — | Added `users.is_active` | Lets you disable staff accounts without deleting history |
