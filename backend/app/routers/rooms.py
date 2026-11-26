"""Public room type endpoints.

File: backend/app/routers/rooms.py
Admin endpoints (POST/PUT/DELETE) are added in Phase 5, behind login.
"""
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.errors import NotFoundError
from app.database.session import get_db
from app.models import RoomType
from app.schemas.room import RoomTypeOut

router = APIRouter(prefix="/rooms", tags=["rooms"])


@router.get("", response_model=list[RoomTypeOut], summary="List all room types")
def list_room_types(db: Session = Depends(get_db)) -> list[RoomTypeOut]:
    room_types = db.scalars(
        select(RoomType)
        .where(RoomType.is_active.is_(True))
        .options(selectinload(RoomType.amenities))  # load amenities in 1 extra query, not 1 per room type
        .order_by(RoomType.base_price)
    ).all()
    return [RoomTypeOut.model_validate(rt) for rt in room_types]


@router.get("/{identifier}", response_model=RoomTypeOut, summary="Get one room type by id or slug")
def get_room_type(identifier: str, db: Session = Depends(get_db)) -> RoomTypeOut:
    """Accepts a numeric id (`/api/rooms/1`) or a slug (`/api/rooms/deluxe-room`)."""
    condition = RoomType.id == int(identifier) if identifier.isdigit() else RoomType.slug == identifier
    room_type = db.scalar(
        select(RoomType).where(condition, RoomType.is_active.is_(True)).options(selectinload(RoomType.amenities))
    )
    if room_type is None:
        raise NotFoundError("Room type not found.")
    return RoomTypeOut.model_validate(room_type)
