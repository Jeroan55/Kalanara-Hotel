"""Load the demo hotel data: 4 room types, their amenities and 48 rooms.

File: backend/app/seed.py
Run:  docker compose exec api python -m app.seed
      docker compose exec api python -m app.seed --demo-reservations   (also ~40 sample bookings)

Safe to run repeatedly ("idempotent"): existing rows are updated, missing rows
are added, and nothing is duplicated. All data is fictional demo data.
"""
import argparse
import random
from datetime import timedelta
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database.session import SessionLocal
from app.models import (Amenity, Guest, Reservation, ReservationRoom, ReservationStatus, Room, RoomStatus,
                        RoomType)
from app.services.availability_service import find_free_rooms, hotel_today, stay_range
from app.services.booking_service import generate_booking_reference

ROOM_TYPES = [
    {
        "slug": "deluxe-room",
        "name": "Deluxe Room",
        "description": "Our calm, well-proportioned standard: a generous bed, a proper desk and a rain shower.",
        "capacity": 2,
        "bed_configuration": "1 king or 2 twin beds",
        "room_size_sqm": Decimal("32"),
        "base_price": Decimal("1450000"),
        "amenities": ["Rain shower", "Smart TV", "Coffee machine", "Work desk", "In-room safe",
                      "Minibar", "Air conditioning", "Free Wi-Fi", "Blackout curtains"],
        # (floor, how many rooms on that floor)
        "floors": [(3, 6), (4, 6), (5, 6), (6, 6), (7, 6)],
    },
    {
        "slug": "executive-suite",
        "name": "Executive Suite",
        "description": "A separate lounge with sofa and writing desk, a deep bathtub and skyline views.",
        "capacity": 2,
        "bed_configuration": "1 king bed",
        "room_size_sqm": Decimal("48"),
        "base_price": Decimal("2600000"),
        "amenities": ["Separate lounge", "Bathtub", "Rain shower", "Smart TV", "Coffee machine",
                      "Work desk", "Minibar", "Free Wi-Fi", "Rooftop bar evening drinks"],
        "floors": [(8, 5), (9, 5)],
    },
    {
        "slug": "family-suite",
        "name": "Family Suite",
        "description": "Two connecting rooms and two bathrooms, so everyone gets space and a good night's sleep.",
        "capacity": 4,
        "bed_configuration": "1 king + 2 single beds",
        "room_size_sqm": Decimal("62"),
        "base_price": Decimal("3200000"),
        "amenities": ["Connecting rooms", "Two bathrooms", "Sitting area", "Smart TV",
                      "Kids' amenity kit", "Minibar", "Free Wi-Fi", "Blackout curtains", "Air conditioning"],
        "floors": [(10, 4), (11, 3)],
    },
    {
        "slug": "presidential-suite",
        "name": "Presidential Suite",
        "description": "The top floor: two bedrooms, a dining room, a private terrace and a dedicated butler.",
        "capacity": 4,
        "bed_configuration": "2 king beds",
        "room_size_sqm": Decimal("120"),
        "base_price": Decimal("9500000"),
        "amenities": ["Private terrace", "Butler service", "Two bathrooms", "Bathtub", "Dining room",
                      "Airport transfers", "Smart TV", "Free Wi-Fi", "Minibar"],
        "floors": [(12, 1)],
    },
]


def get_or_create_amenity(db: Session, name: str) -> Amenity:
    amenity = db.scalar(select(Amenity).where(Amenity.name == name))
    if amenity is None:
        amenity = Amenity(name=name)
        db.add(amenity)
    return amenity


def seed(db: Session) -> dict[str, int]:
    counts = {"room_types": 0, "rooms_added": 0}
    for data in ROOM_TYPES:
        fields = {k: v for k, v in data.items() if k not in ("amenities", "floors")}
        room_type = db.scalar(select(RoomType).where(RoomType.slug == data["slug"]))
        if room_type is None:
            room_type = RoomType(**fields)
            db.add(room_type)
        else:
            for key, value in fields.items():
                setattr(room_type, key, value)
        room_type.amenities = [get_or_create_amenity(db, name) for name in data["amenities"]]
        db.flush()  # sends the INSERT so room_type.id exists for the rooms below
        counts["room_types"] += 1

        existing = set(db.scalars(select(Room.room_number)))
        for floor, count in data["floors"]:
            for n in range(1, count + 1):
                number = f"{floor}{n:02d}"  # floor 3, room 1 -> "301"; floor 12 -> "1201"
                if number not in existing:
                    db.add(Room(room_type_id=room_type.id, room_number=number, floor=floor,
                                status=RoomStatus.AVAILABLE))
                    counts["rooms_added"] += 1
    return counts


DEMO_GUESTS = [
    ("Ayu Lestari", "+62 812 3456 7801"), ("Bayu Pratama", "+62 812 3456 7802"),
    ("Citra Wulandari", "+62 812 3456 7803"), ("Daniel Kurniawan", "+62 812 3456 7804"),
    ("Emma Thompson-Reyes", "+44 20 7946 0105"), ("Farhan Hakim", "+60 12 345 6706"),
    ("Grace Liu", "+65 8123 4507"), ("Hendra Wijaya", "+62 812 3456 7808"),
    ("Intan Permata", "+62 812 3456 7809"), ("Kenji Sato", "+81 90 1234 5610"),
    ("Laura Becker", "+49 30 1234 5611"), ("Made Suarsana", "+62 812 3456 7812"),
]
DEMO_REQUESTS = [None, None, None, "Late arrival, around 23:00", "High floor, please",
                 "Celebrating an anniversary", "Baby cot needed", "Quiet room away from the lift"]


def seed_demo_reservations(db: Session, count: int = 40) -> int:
    """Fictional bookings spread from 3 weeks ago to 6 weeks ahead, so the dashboard has
    something to show. Skipped if the database already holds 10+ reservations."""
    if (db.scalar(select(func.count(Reservation.id))) or 0) >= 10:
        return 0
    rng = random.Random(42)  # fixed seed: the same demo data every time
    today = hotel_today()
    guests = []
    for name, phone in DEMO_GUESTS:
        email = name.lower().replace(" ", ".").replace("-", "") + "@example.com"
        guest = db.scalar(select(Guest).where(Guest.email == email)) or Guest(full_name=name, email=email, phone=phone)
        db.add(guest)
        guests.append(guest)
    room_types = db.scalars(select(RoomType).where(RoomType.is_active.is_(True))).all()
    weights = {"deluxe-room": 6, "executive-suite": 3, "family-suite": 2, "presidential-suite": 1}

    created = 0
    for _ in range(count):
        room_type = rng.choices(room_types, weights=[weights.get(rt.slug, 1) for rt in room_types])[0]
        check_in = today + timedelta(days=rng.randint(-21, 42))
        nights = rng.choice([1, 2, 2, 3, 3, 4, 5, 7])
        check_out = check_in + timedelta(days=nights)
        rooms = find_free_rooms(db, room_type.id, check_in, check_out, 1)
        if not rooms:
            continue
        if check_out <= today:
            status = rng.choice([ReservationStatus.COMPLETED] * 5 + [ReservationStatus.CANCELLED])
        elif check_in <= today:
            status = ReservationStatus.CONFIRMED
        else:
            status = rng.choice([ReservationStatus.PENDING, ReservationStatus.CONFIRMED,
                                 ReservationStatus.CONFIRMED, ReservationStatus.CANCELLED])
        reservation = Reservation(
            booking_reference=generate_booking_reference(), guest=rng.choice(guests), room_type=room_type,
            check_in=check_in, check_out=check_out, number_of_guests=rng.randint(1, room_type.capacity),
            number_of_rooms=1, total_price=room_type.base_price * nights, status=status,
            special_requests=rng.choice(DEMO_REQUESTS),
        )
        reservation.rooms = [ReservationRoom(room=rooms[0], stay=stay_range(check_in, check_out),
                                             nightly_rate=room_type.base_price,
                                             is_active=status != ReservationStatus.CANCELLED)]
        db.add(reservation)
        db.flush()
        created += 1
    return created


def main() -> None:
    parser = argparse.ArgumentParser(description="Load demo data.")
    parser.add_argument("--demo-reservations", action="store_true", help="also add ~40 sample bookings")
    args = parser.parse_args()
    with SessionLocal() as db:
        counts = seed(db)
        db.commit()
        total_rooms = len(db.scalars(select(Room.id)).all())
        print(f"Seeded {counts['room_types']} room types; added {counts['rooms_added']} rooms "
              f"({total_rooms} rooms in total).")
        if args.demo_reservations:
            created = seed_demo_reservations(db)
            db.commit()
            print(f"Added {created} demo reservations." if created
                  else "Demo reservations skipped: the database already has 10 or more.")


if __name__ == "__main__":
    main()
