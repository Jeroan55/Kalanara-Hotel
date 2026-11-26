"""Room type schemas (what the API returns about rooms).

File: backend/app/schemas/room.py

Schemas are separate from models on purpose: the model is how data is STORED,
the schema is what the outside world is allowed to SEE or SEND.
"""
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.enums import RoomStatus
from app.schemas.common import Money


class RoomTypeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # can be built straight from a SQLAlchemy object

    id: int
    slug: str
    name: str
    description: str
    capacity: int
    bed_configuration: str
    room_size_sqm: Money
    base_price: Money
    amenities: list[str]

    @field_validator("amenities", mode="before")
    @classmethod
    def amenity_names(cls, value: list) -> list[str]:
        # The model holds Amenity objects; the API returns just their names
        return [a.name if hasattr(a, "name") else a for a in value]


class RoomTypeSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    slug: str
    name: str


# ---------------- staff/admin schemas (Phase 5) ----------------

AmenityName = Annotated[str, Field(min_length=1, max_length=80)]


class RoomTypeIn(BaseModel):
    """Create or fully replace a room type (admin only)."""

    model_config = ConfigDict(str_strip_whitespace=True)

    slug: str = Field(pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$", max_length=80, examples=["garden-room"])
    name: str = Field(min_length=2, max_length=100)
    description: str = Field(default="", max_length=2000)
    capacity: int = Field(ge=1, le=10)
    bed_configuration: str = Field(min_length=1, max_length=100)
    room_size_sqm: Decimal = Field(gt=0, le=9999)
    base_price: Decimal = Field(ge=0, le=10_000_000_000, decimal_places=2)
    amenities: list[AmenityName] = Field(default_factory=list, max_length=30)
    is_active: bool = True


class RoomTypeAdminOut(RoomTypeOut):
    is_active: bool
    room_count: int = 0


class RoomTypeRef(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    name: str


class RoomOut(BaseModel):
    """A physical room, as staff see it."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    room_number: str
    floor: int
    status: RoomStatus
    room_type: RoomTypeRef
    occupied_tonight: bool = False


class RoomCreate(BaseModel):
    room_type_id: int
    room_number: str = Field(pattern=r"^[A-Za-z0-9-]{1,10}$")
    floor: int = Field(ge=0, le=200)
    status: RoomStatus = RoomStatus.AVAILABLE


class RoomUpdate(BaseModel):
    """Partial update: only the fields sent are changed.
    Staff may change `status`; everything else is admin only."""

    room_type_id: int | None = None
    room_number: str | None = Field(default=None, pattern=r"^[A-Za-z0-9-]{1,10}$")
    floor: int | None = Field(default=None, ge=0, le=200)
    status: RoomStatus | None = None
