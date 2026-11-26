"""Room types (what guests book), amenities, and physical rooms (inventory).

File: backend/app/models/room.py

A RoomType is the product ("Deluxe Room", IDR 1,450,000).
A Room is one physical door with a number ("Room 304") belonging to a type.
Availability = sellable Rooms of a type minus Rooms with an overlapping stay.
"""
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (CheckConstraint, Column, Enum, ForeignKey, Numeric, SmallInteger,
                        String, Table, Text, true)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, CreatedAtMixin, TimestampMixin
from app.models.enums import RoomStatus, sql_in_list

if TYPE_CHECKING:
    from app.models.reservation import ReservationRoom

# Many-to-many link: a room type has many amenities; an amenity belongs to many types.
# A plain Table (not a class) because it holds nothing but the two foreign keys.
room_type_amenities = Table(
    "room_type_amenities",
    Base.metadata,
    Column("room_type_id", ForeignKey("room_types.id", ondelete="CASCADE"), primary_key=True),
    Column("amenity_id", ForeignKey("amenities.id", ondelete="CASCADE"), primary_key=True),
)


class Amenity(Base):
    __tablename__ = "amenities"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80), unique=True)

    def __repr__(self) -> str:
        return f"<Amenity {self.name}>"


class RoomType(TimestampMixin, Base):
    __tablename__ = "room_types"
    __table_args__ = (
        CheckConstraint("capacity BETWEEN 1 AND 10", name="capacity_range"),
        CheckConstraint("base_price >= 0", name="base_price_not_negative"),
        CheckConstraint("room_size_sqm > 0", name="room_size_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    # Links to the WordPress room page with the same slug (docs/architecture.md)
    slug: Mapped[str] = mapped_column(String(80), unique=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    description: Mapped[str] = mapped_column(Text, default="")
    capacity: Mapped[int] = mapped_column(SmallInteger)
    bed_configuration: Mapped[str] = mapped_column(String(100))
    room_size_sqm: Mapped[Decimal] = mapped_column(Numeric(6, 1))
    base_price: Mapped[Decimal] = mapped_column(Numeric(12, 2))  # per night, IDR
    is_active: Mapped[bool] = mapped_column(default=True, server_default=true())

    rooms: Mapped[list["Room"]] = relationship(back_populates="room_type")
    amenities: Mapped[list[Amenity]] = relationship(secondary=room_type_amenities, order_by=Amenity.name)

    def __repr__(self) -> str:
        return f"<RoomType {self.slug}>"


class Room(CreatedAtMixin, Base):
    __tablename__ = "rooms"
    __table_args__ = (
        CheckConstraint(f"status IN ({sql_in_list(RoomStatus)})", name="status_valid"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    # RESTRICT: a room type that still has rooms cannot be deleted by accident
    room_type_id: Mapped[int] = mapped_column(ForeignKey("room_types.id", ondelete="RESTRICT"), index=True)
    room_number: Mapped[str] = mapped_column(String(10), unique=True)
    floor: Mapped[int] = mapped_column(SmallInteger)
    status: Mapped[RoomStatus] = mapped_column(
        Enum(RoomStatus, native_enum=False, create_constraint=False, length=20,
             values_callable=lambda e: [m.value for m in e]),
        default=RoomStatus.AVAILABLE,
        server_default=RoomStatus.AVAILABLE.value,
    )

    room_type: Mapped[RoomType] = relationship(back_populates="rooms")
    stays: Mapped[list["ReservationRoom"]] = relationship(back_populates="room")

    def __repr__(self) -> str:
        return f"<Room {self.room_number} ({self.status.value})>"
