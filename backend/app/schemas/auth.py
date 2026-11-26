"""Login and user schemas.

File: backend/app/schemas/auth.py
"""
from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import UserRole


class LoginIn(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1, max_length=200)


class UserOut(BaseModel):
    """Never includes hashed_password."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    role: UserRole
    is_active: bool
