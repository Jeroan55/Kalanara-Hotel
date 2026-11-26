"""Reservation request and response schemas.

File: backend/app/schemas/reservation.py
"""
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.models.enums import ReservationStatus
from app.schemas.common import Money
from app.schemas.room import RoomTypeSummary

PHONE_PATTERN = r"^\+?[0-9\s\-()]{7,20}$"


class GuestIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)  # "  Ayu " -> "Ayu"

    full_name: str = Field(min_length=2, max_length=120, examples=["Ayu Lestari"])
    email: EmailStr = Field(examples=["ayu@example.com"])
    phone: str = Field(pattern=PHONE_PATTERN, examples=["+62 812 3456 7890"])

    @field_validator("email")
    @classmethod
    def lowercase_email(cls, value: str) -> str:
        return value.lower()


class ReservationCreate(BaseModel):
    """What the website sends to book. Prices are NOT accepted from the client:
    the server always calculates them, so nobody can book a suite for 1 rupiah."""

    model_config = ConfigDict(str_strip_whitespace=True)

    room_type: str = Field(pattern=r"^[a-z0-9-]{1,80}$", examples=["deluxe-room"])
    check_in: date
    check_out: date
    number_of_guests: int = Field(ge=1, le=40, examples=[2])
    number_of_rooms: int = Field(default=1, ge=1, le=10)
    guest: GuestIn
    special_requests: str | None = Field(default=None, max_length=1000, examples=["High floor, please"])


class GuestOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    full_name: str
    email: str
    phone: str


class ReservationOut(BaseModel):
    """What a guest sees about their own booking. Room numbers are internal and not shown."""

    model_config = ConfigDict(from_attributes=True)

    booking_reference: str
    status: ReservationStatus
    room_type: RoomTypeSummary
    check_in: date
    check_out: date
    nights: int
    number_of_guests: int
    number_of_rooms: int
    total_price: Money
    special_requests: str | None
    guest: GuestOut
    created_at: datetime


# ---------------- staff schemas (Phase 5) ----------------
class GuestRef(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: str
    phone: str


class ReservationAdminOut(ReservationOut):
    """What staff see: everything a guest sees, plus ids and assigned room numbers."""

    id: int
    guest: GuestRef
    rooms: list[str]          # room numbers, e.g. ["304", "305"]
    updated_at: datetime

    @field_validator("rooms", mode="before")
    @classmethod
    def room_numbers(cls, value: list) -> list[str]:
        return sorted(r.room.room_number if hasattr(r, "room") else r for r in value)


class ReservationPage(BaseModel):
    items: list[ReservationAdminOut]
    total: int    # matches the filters, ignoring limit/offset (for pagination)
    limit: int
    offset: int


class ReservationUpdate(BaseModel):
    """Fields staff may edit. Dates and room type are changed by cancelling and rebooking,
    because they affect room assignment and price."""

    model_config = ConfigDict(str_strip_whitespace=True)

    number_of_guests: int | None = Field(default=None, ge=1, le=40)
    special_requests: str | None = Field(default=None, max_length=1000)


class StatusUpdate(BaseModel):
    status: ReservationStatus
