"""Numbers for the staff dashboard.

File: backend/app/services/stats_service.py
"""
from datetime import timedelta

from sqlalchemy import Date, func, literal, select
from sqlalchemy.orm import Session

from app.models import Reservation, ReservationRoom, ReservationStatus, Room, RoomStatus, RoomType
from app.services.availability_service import hotel_today
from app.services.reservation_admin_service import _with_details

S = ReservationStatus


def occupied_room_count(db: Session, day) -> int:
    """Sellable rooms with an active stay covering the night of `day`."""
    return db.scalar(
        select(func.count(func.distinct(ReservationRoom.room_id)))
        .join(Room, Room.id == ReservationRoom.room_id)
        .where(
            ReservationRoom.is_active.is_(True),
            # SQL: stay @> DATE 'day'. The explicit Date type stops the driver from
            # trying to send the single day as a date *range*.
            ReservationRoom.stay.op("@>", is_comparison=True)(literal(day, Date)),
            Room.status == RoomStatus.AVAILABLE,
        )
    ) or 0


def dashboard_stats(db: Session) -> dict:
    today = hotel_today()

    by_status = dict(db.execute(select(Reservation.status, func.count()).group_by(Reservation.status)).all())
    reservations = {s.value: by_status.get(s, 0) for s in S}
    reservations["total"] = sum(by_status.values())

    total_rooms = db.scalar(select(func.count(Room.id))) or 0
    sellable = db.scalar(select(func.count(Room.id)).where(Room.status == RoomStatus.AVAILABLE)) or 0
    occupied = occupied_room_count(db, today)

    def count_where(*conditions) -> int:
        return db.scalar(select(func.count(Reservation.id)).where(*conditions)) or 0

    occupancy = []
    for offset in range(14):
        day = today + timedelta(days=offset)
        used = occupied_room_count(db, day)
        occupancy.append({"date": day, "occupied": used,
                          "occupancy_rate": round(100 * used / sellable, 1) if sellable else 0.0})

    by_type = db.execute(
        select(RoomType.name, func.count(Reservation.id))
        .join(Reservation, Reservation.room_type_id == RoomType.id)
        .where(Reservation.status != S.CANCELLED)
        .group_by(RoomType.name)
        .order_by(func.count(Reservation.id).desc())
    ).all()

    recent = db.scalars(
        _with_details(select(Reservation)).order_by(Reservation.created_at.desc(), Reservation.id.desc()).limit(5)
    ).unique().all()

    return {
        "today": today,
        "reservations": reservations,
        "rooms": {
            "total": total_rooms,
            "sellable": sellable,
            "out_of_order": total_rooms - sellable,
            "occupied_tonight": occupied,
            "available_tonight": max(sellable - occupied, 0),
        },
        "arrivals_today": count_where(Reservation.check_in == today, Reservation.status.in_([S.PENDING, S.CONFIRMED])),
        "departures_today": count_where(Reservation.check_out == today, Reservation.status.in_([S.CONFIRMED, S.COMPLETED])),
        "booked_value": db.scalar(
            select(func.coalesce(func.sum(Reservation.total_price), 0))
            .where(Reservation.status.in_([S.CONFIRMED, S.COMPLETED]))
        ),
        "occupancy_next_14_days": occupancy,
        "reservations_by_room_type": [{"name": name, "count": count} for name, count in by_type],
        "recent_reservations": list(recent),
    }
