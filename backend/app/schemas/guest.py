"""Guest schemas for staff.

File: backend/app/schemas/guest.py
"""
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.models.enums import ReservationStatus
from app.schemas.common import Money
from app.schemas.reservation import PHONE_PATTERN
from app.schemas.room import RoomTypeSummary


class GuestListItem(BaseModel):
    id: int
    full_name: str
    email: str
    phone: str
    created_at: datetime
    reservation_count: int
    last_check_in: date | None


class GuestPage(BaseModel):
    items: list[GuestListItem]
    total: int
    limit: int
    offset: int


class GuestReservation(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_reference: str
    status: ReservationStatus
    room_type: RoomTypeSummary
    check_in: date
    check_out: date
    nights: int
    total_price: Money


class GuestDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: str
    phone: str
    created_at: datetime
    reservations: list[GuestReservation]  # newest stay first


class GuestUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    phone: str = Field(pattern=PHONE_PATTERN)

    @field_validator("email")
    @classmethod
    def lowercase_email(cls, value: str) -> str:
        return value.lower()
