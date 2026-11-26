"""Reservations and the physical rooms assigned to them.

File: backend/app/models/reservation.py

- Reservation: one booking with one booking reference (guest, dates, totals, status).
- ReservationRoom: one physical room assigned to that booking for its stay.

The overbooking guard lives on reservation_rooms: PostgreSQL refuses two
ACTIVE rows for the same room whose stays overlap (docs/decisions.md, ADR-003).
"""
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (CheckConstraint, Enum, ForeignKey, Numeric, SmallInteger, String,
                        UniqueConstraint, text, true)
from sqlalchemy.dialects.postgresql import DATERANGE, ExcludeConstraint, Range
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin
from app.models.enums import ReservationStatus, sql_in_list

if TYPE_CHECKING:
    from app.models.guest import Guest
    from app.models.room import Room, RoomType


class Reservation(TimestampMixin, Base):
    __tablename__ = "reservations"
    __table_args__ = (
        CheckConstraint("check_out > check_in", name="dates_in_order"),
        CheckConstraint("number_of_guests BETWEEN 1 AND 40", name="guests_range"),
        CheckConstraint("number_of_rooms BETWEEN 1 AND 10", name="rooms_range"),
        CheckConstraint("total_price >= 0", name="total_not_negative"),
        CheckConstraint(f"status IN ({sql_in_list(ReservationStatus)})", name="status_valid"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    booking_reference: Mapped[str] = mapped_column(String(12), unique=True)
    guest_id: Mapped[int] = mapped_column(ForeignKey("guests.id", ondelete="RESTRICT"), index=True)
    room_type_id: Mapped[int] = mapped_column(ForeignKey("room_types.id", ondelete="RESTRICT"))
    check_in: Mapped[date] = mapped_column(index=True)
    check_out: Mapped[date]
    number_of_guests: Mapped[int] = mapped_column(SmallInteger)
    number_of_rooms: Mapped[int] = mapped_column(SmallInteger, default=1)
    total_price: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    status: Mapped[ReservationStatus] = mapped_column(
        Enum(ReservationStatus, native_enum=False, create_constraint=False, length=20,
             values_callable=lambda e: [m.value for m in e]),
        default=ReservationStatus.PENDING,
        server_default=ReservationStatus.PENDING.value,
        index=True,
    )
    special_requests: Mapped[str | None] = mapped_column(String(1000))

    guest: Mapped["Guest"] = relationship(back_populates="reservations")
    room_type: Mapped["RoomType"] = relationship()
    # cascade: assigned rooms are created/deleted together with their reservation
    rooms: Mapped[list["ReservationRoom"]] = relationship(
        back_populates="reservation", cascade="all, delete-orphan"
    )

    @property
    def nights(self) -> int:
        return (self.check_out - self.check_in).days

    def __repr__(self) -> str:
        return f"<Reservation {self.booking_reference} {self.status.value}>"


class ReservationRoom(Base):
    __tablename__ = "reservation_rooms"
    __table_args__ = (
        UniqueConstraint("reservation_id", "room_id", name="reservation_room_once"),
        CheckConstraint("NOT isempty(stay)", name="stay_not_empty"),
        CheckConstraint("nightly_rate >= 0", name="rate_not_negative"),
        # THE overbooking guard. Requires the btree_gist extension (created in the migration).
        ExcludeConstraint(
            ("room_id", "="),
            ("stay", "&&"),
            name="no_overlapping_stays",
            using="gist",
            where=text("is_active"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    reservation_id: Mapped[int] = mapped_column(ForeignKey("reservations.id", ondelete="CASCADE"), index=True)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id", ondelete="RESTRICT"), index=True)
    # Half-open range [check_in, check_out): the check-out day is free for the next guest
    stay: Mapped[Range[date]] = mapped_column(DATERANGE)
    nightly_rate: Mapped[Decimal] = mapped_column(Numeric(12, 2))  # price snapshot at booking time
    # False once the reservation is cancelled, which releases the room
    is_active: Mapped[bool] = mapped_column(default=True, server_default=true())

    reservation: Mapped[Reservation] = relationship(back_populates="rooms")
    room: Mapped["Room"] = relationship(back_populates="stays")
