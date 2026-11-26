"""Guests who make reservations.

File: backend/app/models/guest.py

Emails are stored lower-cased (the API normalises them before saving), so a
plain UNIQUE constraint is enough to keep one record per guest.
"""
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, CreatedAtMixin

if TYPE_CHECKING:  # avoids circular imports at runtime; only for type checkers/editors
    from app.models.reservation import Reservation


class Guest(CreatedAtMixin, Base):
    __tablename__ = "guests"
    __table_args__ = (
        CheckConstraint("email = lower(email)", name="email_lowercase"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(254), unique=True)
    phone: Mapped[str] = mapped_column(String(32))

    reservations: Mapped[list["Reservation"]] = relationship(back_populates="guest")

    def __repr__(self) -> str:
        return f"<Guest {self.id} {self.email}>"
