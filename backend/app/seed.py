"""Load the demo hotel data: 4 room types, their amenities and 48 rooms.

File: backend/app/seed.py
Run:  docker compose exec api python -m app.seed

Safe to run repeatedly ("idempotent"): existing rows are updated, missing rows
are added, and nothing is duplicated. All data is fictional demo data.
"""
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.session import SessionLocal
from app.models import Amenity, Room, RoomStatus, RoomType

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


def main() -> None:
    with SessionLocal() as db:
        counts = seed(db)
        db.commit()
        total_rooms = len(db.scalars(select(Room.id)).all())
    print(f"Seeded {counts['room_types']} room types; added {counts['rooms_added']} rooms "
          f"({total_rooms} rooms in total).")


if __name__ == "__main__":
    main()
