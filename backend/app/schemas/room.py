"""Room type schemas (what the API returns about rooms).

File: backend/app/schemas/room.py

Schemas are separate from models on purpose: the model is how data is STORED,
the schema is what the outside world is allowed to SEE or SEND.
"""
from pydantic import BaseModel, ConfigDict, field_validator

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
