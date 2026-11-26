"""Staff accounts for the admin dashboard.

File: backend/app/models/user.py
"""
from sqlalchemy import CheckConstraint, Enum, String, true
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, CreatedAtMixin
from app.models.enums import UserRole, sql_in_list


class User(CreatedAtMixin, Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint(f"role IN ({sql_in_list(UserRole)})", name="role_valid"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True)
    email: Mapped[str] = mapped_column(String(254), unique=True)
    # Only ever a hash (Argon2/bcrypt, Phase 5). The plain password is never stored.
    hashed_password: Mapped[str] = mapped_column(String(255))
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, native_enum=False, create_constraint=False, length=20,
             values_callable=lambda e: [m.value for m in e]),
        default=UserRole.STAFF,
    )
    is_active: Mapped[bool] = mapped_column(default=True, server_default=true())

    def __repr__(self) -> str:
        return f"<User {self.username} ({self.role.value})>"
