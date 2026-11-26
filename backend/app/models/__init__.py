"""Import every model here so that `Base.metadata` knows all tables.

File: backend/app/models/__init__.py
Alembic and the app import `app.models` once; that registers everything.
"""
from app.models.enums import ReservationStatus, RoomStatus, UserRole
from app.models.guest import Guest
from app.models.reservation import Reservation, ReservationRoom
from app.models.room import Amenity, Room, RoomType, room_type_amenities
from app.models.user import User

__all__ = [
    "Amenity", "Guest", "Reservation", "ReservationRoom", "ReservationStatus",
    "Room", "RoomStatus", "RoomType", "User", "UserRole", "room_type_amenities",
]
