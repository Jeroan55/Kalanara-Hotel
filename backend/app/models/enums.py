"""Allowed values for status/role columns.

File: backend/app/models/enums.py

They're stored as plain text in PostgreSQL with a CHECK constraint, rather
than as native PostgreSQL ENUM types, because adding a new value later is a
one-line migration instead of an awkward ALTER TYPE.
"""
import enum


class UserRole(str, enum.Enum):
    ADMIN = "admin"   # everything, including rooms, prices and staff accounts
    STAFF = "staff"   # reservations and guests


class RoomStatus(str, enum.Enum):
    """Whether a physical room can be SOLD. Occupancy is never stored here:
    it is always calculated from reservations."""
    AVAILABLE = "available"
    MAINTENANCE = "maintenance"
    OUT_OF_SERVICE = "out_of_service"


class ReservationStatus(str, enum.Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"


# Statuses that hold room inventory (see docs/decisions.md, ADR-005)
ACTIVE_RESERVATION_STATUSES = {ReservationStatus.PENDING, ReservationStatus.CONFIRMED, ReservationStatus.COMPLETED}


def sql_in_list(enum_cls: type[enum.Enum]) -> str:
    """'admin', 'staff' -> used to build CHECK constraints from the enum itself."""
    return ", ".join(f"'{member.value}'" for member in enum_cls)
