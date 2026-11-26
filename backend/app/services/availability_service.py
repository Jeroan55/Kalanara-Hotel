"""Availability: which rooms are free for a stay, and what it costs.

File: backend/app/services/availability_service.py

A room is OCCUPIED for a stay if it has an active reservation_rooms row whose
date range overlaps the requested range. Ranges are half-open [check_in, check_out),
so a stay ending on the 13th does not overlap one starting on the 13th.
"""
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import Select, func, select
from sqlalchemy.dialects.postgresql import Range
from sqlalchemy.orm import Session, selectinload

from app.core.config import get_settings
from app.core.errors import ValidationFailed
from app.models import ReservationRoom, Room, RoomStatus, RoomType

MAX_NIGHTS = 30
MAX_DAYS_AHEAD = 365


def hotel_today() -> date:
    """Today's date in the hotel's time zone (the server clock is usually UTC)."""
    return datetime.now(ZoneInfo(get_settings().hotel_timezone)).date()


def validate_stay(check_in: date, check_out: date) -> int:
    """Check the dates make sense and return the number of nights."""
    today = hotel_today()
    if check_out <= check_in:
        raise ValidationFailed("Check-out must be at least one night after check-in.", field="check_out")
    if check_in < today:
        raise ValidationFailed("Check-in can't be in the past.", field="check_in")
    if check_in > today + timedelta(days=MAX_DAYS_AHEAD):
        raise ValidationFailed(f"Bookings open up to {MAX_DAYS_AHEAD} days ahead.", field="check_in")
    nights = (check_out - check_in).days
    if nights > MAX_NIGHTS:
        raise ValidationFailed(f"Online bookings are limited to {MAX_NIGHTS} nights.", field="check_out")
    return nights


def stay_range(check_in: date, check_out: date) -> Range[date]:
    return Range(check_in, check_out, bounds="[)")


def _occupied_room_ids(check_in: date, check_out: date) -> Select:
    """Sub-query: ids of rooms with an active stay overlapping the dates (SQL operator &&)."""
    return select(ReservationRoom.room_id).where(
        ReservationRoom.is_active.is_(True),
        ReservationRoom.stay.overlaps(stay_range(check_in, check_out)),
    )


def _free_rooms_query(check_in: date, check_out: date) -> Select:
    return select(Room).where(
        Room.status == RoomStatus.AVAILABLE,
        Room.id.not_in(_occupied_room_ids(check_in, check_out)),
    )


def count_free_rooms_by_type(db: Session, check_in: date, check_out: date) -> dict[int, int]:
    """{room_type_id: number of free rooms} for the stay, in a single query."""
    free = _free_rooms_query(check_in, check_out).subquery()
    rows = db.execute(select(free.c.room_type_id, func.count()).group_by(free.c.room_type_id))
    return {room_type_id: count for room_type_id, count in rows}


def find_free_rooms(db: Session, room_type_id: int, check_in: date, check_out: date, limit: int) -> list[Room]:
    """Pick specific free rooms to assign, and LOCK them until the transaction ends.

    SKIP LOCKED: if another booking is assigning a room right now, skip it and
    take the next one, instead of waiting. The exclusion constraint remains the
    final safety net if two requests still collide.
    """
    stmt = (
        _free_rooms_query(check_in, check_out)
        .where(Room.room_type_id == room_type_id)
        .order_by(Room.floor, Room.room_number)
        .limit(limit)
        .with_for_update(skip_locked=True)
    )
    return list(db.scalars(stmt))


def check_availability(db: Session, check_in: date, check_out: date, guests: int, rooms: int,
                       room_type_slug: str | None = None) -> dict:
    nights = validate_stay(check_in, check_out)
    if guests < rooms:
        raise ValidationFailed("Each room needs at least one guest.", field="guests")

    query = (
        select(RoomType)
        .where(RoomType.is_active.is_(True))
        .options(selectinload(RoomType.amenities))
        .order_by(RoomType.base_price)
    )
    if room_type_slug:
        query = query.where(RoomType.slug == room_type_slug)
    room_types = db.scalars(query).all()
    free_counts = count_free_rooms_by_type(db, check_in, check_out)

    results = []
    for room_type in room_types:
        available = free_counts.get(room_type.id, 0)
        results.append({
            "room_type": room_type,
            "available_rooms": available,
            "bookable": available >= rooms and guests <= room_type.capacity * rooms,
            "price_per_night": room_type.base_price,
            "total_price": room_type.base_price * nights * rooms,
        })

    return {"check_in": check_in, "check_out": check_out, "nights": nights,
            "guests": guests, "rooms": rooms, "results": results}
