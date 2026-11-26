"""Availability search result.

File: backend/app/schemas/availability.py
"""
from datetime import date

from pydantic import BaseModel

from app.schemas.common import Money
from app.schemas.room import RoomTypeOut


class RoomTypeAvailability(BaseModel):
    room_type: RoomTypeOut
    available_rooms: int        # free rooms of this type for the whole stay
    bookable: bool              # enough rooms AND enough beds for the party
    price_per_night: Money
    total_price: Money          # price_per_night x nights x rooms


class AvailabilityOut(BaseModel):
    check_in: date
    check_out: date
    nights: int
    guests: int
    rooms: int
    results: list[RoomTypeAvailability]
