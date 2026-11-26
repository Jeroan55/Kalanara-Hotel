"""Dashboard statistics.

File: backend/app/schemas/dashboard.py
"""
from datetime import date

from pydantic import BaseModel

from app.schemas.common import Money
from app.schemas.reservation import ReservationAdminOut


class ReservationCounts(BaseModel):
    total: int
    pending: int
    confirmed: int
    cancelled: int
    completed: int


class RoomCounts(BaseModel):
    total: int               # all physical rooms
    sellable: int            # status "available"
    out_of_order: int        # maintenance or out of service
    occupied_tonight: int    # sellable rooms with an active stay tonight
    available_tonight: int   # sellable rooms that are free tonight


class DailyOccupancy(BaseModel):
    date: date
    occupied: int
    occupancy_rate: float    # 0-100, share of sellable rooms


class RoomTypeCount(BaseModel):
    name: str
    count: int


class StatsOut(BaseModel):
    today: date
    reservations: ReservationCounts
    rooms: RoomCounts
    arrivals_today: int
    departures_today: int
    booked_value: Money      # confirmed + completed reservations
    occupancy_next_14_days: list[DailyOccupancy]
    reservations_by_room_type: list[RoomTypeCount]
    recent_reservations: list[ReservationAdminOut]
