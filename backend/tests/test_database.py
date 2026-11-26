"""Tests for the database schema and its safety rules.

File: backend/tests/test_database.py

These prove the rules hold *in PostgreSQL itself*, no matter which code
(API, admin, a script) writes the data.
"""
from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import Range
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import (Guest, Reservation, ReservationRoom, ReservationStatus, Room,
                        RoomStatus, RoomType)
from app.seed import seed


# ---------- helpers ----------
def make_room(db: Session, number: str = "T101") -> Room:
    tag = uuid4().hex[:8]  # unique per call, so only the room number can clash
    room_type = RoomType(slug=f"test-type-{tag}", name=f"Test Type {tag}", description="",
                         capacity=2, bed_configuration="1 king bed",
                         room_size_sqm=Decimal("30"), base_price=Decimal("1000000"))
    room = Room(room_type=room_type, room_number=number, floor=1, status=RoomStatus.AVAILABLE)
    db.add(room)
    db.flush()
    return room


def book(db: Session, room: Room, check_in: date, check_out: date, ref: str,
         status: ReservationStatus = ReservationStatus.PENDING) -> Reservation:
    guest = db.scalar(select(Guest).where(Guest.email == "test.guest@example.com"))
    if guest is None:
        guest = Guest(full_name="Test Guest", email="test.guest@example.com", phone="+62 800 000")
    reservation = Reservation(
        booking_reference=ref, guest=guest, room_type_id=room.room_type_id,
        check_in=check_in, check_out=check_out, number_of_guests=2, number_of_rooms=1,
        total_price=Decimal("2000000"), status=status,
    )
    reservation.rooms.append(ReservationRoom(
        room=room, stay=Range(check_in, check_out, bounds="[)"),
        nightly_rate=Decimal("1000000"),
        is_active=status != ReservationStatus.CANCELLED,
    ))
    db.add(reservation)
    db.flush()  # sends the INSERTs now, so constraint errors are raised here
    return reservation


# ---------- relationships ----------
def test_reservation_links_guest_and_room(db):
    room = make_room(db)
    res = book(db, room, date(2026, 12, 10), date(2026, 12, 13), "KLN-TEST01")
    db.expire_all()  # force a fresh read from the database
    loaded = db.get(Reservation, res.id)
    assert loaded.guest.email == "test.guest@example.com"
    assert loaded.rooms[0].room.room_number == "T101"
    assert loaded.nights == 3
    assert loaded.status == ReservationStatus.PENDING


# ---------- the overbooking guard ----------
def test_overlapping_stays_in_same_room_are_rejected(db):
    room = make_room(db)
    book(db, room, date(2026, 12, 10), date(2026, 12, 13), "KLN-TEST01")
    with pytest.raises(IntegrityError, match="no_overlapping_stays"):
        book(db, room, date(2026, 12, 12), date(2026, 12, 14), "KLN-TEST02")


def test_back_to_back_stays_are_allowed(db):
    room = make_room(db)
    book(db, room, date(2026, 12, 10), date(2026, 12, 13), "KLN-TEST01")
    book(db, room, date(2026, 12, 13), date(2026, 12, 15), "KLN-TEST02")  # check-out day = next check-in


def test_same_dates_in_different_rooms_are_allowed(db):
    book(db, make_room(db, "T101"), date(2026, 12, 10), date(2026, 12, 13), "KLN-TEST01")
    book(db, make_room(db, "T102"), date(2026, 12, 10), date(2026, 12, 13), "KLN-TEST02")


def test_cancelled_stay_releases_the_room(db):
    room = make_room(db)
    book(db, room, date(2026, 12, 10), date(2026, 12, 13), "KLN-TEST01", ReservationStatus.CANCELLED)
    book(db, room, date(2026, 12, 10), date(2026, 12, 13), "KLN-TEST02")


# ---------- other constraints ----------
def test_check_out_must_be_after_check_in(db):
    room = make_room(db)
    with pytest.raises(IntegrityError, match="dates_in_order"):
        book(db, room, date(2026, 12, 10), date(2026, 12, 10), "KLN-TEST01")


def test_room_numbers_are_unique(db):
    make_room(db, "T101")
    with pytest.raises(IntegrityError, match="uq_rooms_room_number"):
        make_room(db, "T101")


def test_invalid_status_is_rejected_by_database(db):
    room = make_room(db)
    with pytest.raises(IntegrityError, match="ck_rooms_status_valid"):
        db.execute(Room.__table__.update().where(Room.id == room.id).values(status="occupied"))


def test_guest_email_must_be_lowercase(db):
    db.add(Guest(full_name="Ayu", email="Ayu@Example.com", phone="+62 811"))
    with pytest.raises(IntegrityError, match="email_lowercase"):
        db.flush()


# ---------- seed data ----------
def test_seed_creates_48_rooms_and_is_idempotent(db):
    seed(db)
    second = seed(db)
    assert second["rooms_added"] == 0  # nothing duplicated on the second run
    seeded_slugs = ["deluxe-room", "executive-suite", "family-suite", "presidential-suite"]
    total = db.scalar(
        select(func.count(Room.id)).join(RoomType).where(RoomType.slug.in_(seeded_slugs))
    )
    assert total == 48
