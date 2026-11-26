"""Two guests try to book the hotel's LAST free room at the same instant.

File: backend/tests/test_booking_concurrency.py

This test needs real, separate database connections that really commit
(a rolled-back test transaction can't show a race between two connections),
so it creates its own data and deletes it again afterwards.
"""
import threading
from datetime import date, timedelta
from decimal import Decimal
from uuid import uuid4

from sqlalchemy import delete, select

from app.core.errors import ConflictError
from app.database.session import SessionLocal
from app.models import Guest, Reservation, Room, RoomStatus, RoomType
from app.schemas.reservation import ReservationCreate
from app.services.booking_service import create_reservation


def test_last_room_cannot_be_sold_twice():
    tag = uuid4().hex[:6]
    emails = [f"race-{tag}-{i}@example.com" for i in range(2)]
    check_in = date.today() + timedelta(days=90)

    with SessionLocal() as db:  # one room type with exactly ONE room
        room_type = RoomType(slug=f"race-{tag}", name=f"Race Room {tag}", description="",
                             capacity=2, bed_configuration="1 king bed",
                             room_size_sqm=Decimal("25"), base_price=Decimal("500000"))
        room_type.rooms = [Room(room_number=f"R{tag[:5]}", floor=1, status=RoomStatus.AVAILABLE)]
        db.add(room_type)
        db.commit()
        room_type_id = room_type.id

    start_together = threading.Barrier(2)
    outcomes: list[str] = []

    def guest_books(email: str) -> None:
        data = ReservationCreate(
            room_type=f"race-{tag}", check_in=check_in, check_out=check_in + timedelta(days=2),
            number_of_guests=1, guest={"full_name": "Race Guest", "email": email, "phone": "+62 811 000 000"},
        )
        with SessionLocal() as session:
            start_together.wait()  # both threads continue at the same moment
            try:
                create_reservation(session, data)
                outcomes.append("booked")
            except ConflictError:
                outcomes.append("sold out")

    threads = [threading.Thread(target=guest_books, args=(email,)) for email in emails]
    try:
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=30)
        assert sorted(outcomes) == ["booked", "sold out"]
    finally:
        with SessionLocal() as db:  # clean up everything this test committed
            db.execute(delete(Reservation).where(Reservation.room_type_id == room_type_id))
            db.execute(delete(Guest).where(Guest.email.in_(emails)))
            db.execute(delete(Room).where(Room.room_type_id == room_type_id))
            db.execute(delete(RoomType).where(RoomType.id == room_type_id))
            db.commit()
            assert db.scalar(select(RoomType).where(RoomType.id == room_type_id)) is None
