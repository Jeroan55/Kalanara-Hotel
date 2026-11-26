"""Room type endpoints: public reading, admin-only changes.

File: backend/app/routers/rooms.py
"""
from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.core.auth import require_admin
from app.core.errors import ConflictError, NotFoundError
from app.database.session import get_db
from app.models import Amenity, RoomType
from app.schemas.room import RoomTypeIn, RoomTypeOut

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


# ---------------- admin endpoints (Phase 5) ----------------
def _get_or_create_amenities(db: Session, names: list[str]) -> list[Amenity]:
    unique = list(dict.fromkeys(n.strip() for n in names if n.strip()))  # de-duplicate, keep order
    existing = {a.name: a for a in db.scalars(select(Amenity).where(Amenity.name.in_(unique)))}
    return [existing.get(name) or Amenity(name=name) for name in unique]


def _save(db: Session, room_type: RoomType) -> RoomTypeOut:
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ConflictError("A room type with that name or slug already exists.", field="slug") from None
    db.refresh(room_type)
    return RoomTypeOut.model_validate(room_type)


@router.post("", response_model=RoomTypeOut, status_code=status.HTTP_201_CREATED,
             dependencies=[Depends(require_admin)], summary="Create a room type (admin)")
def create_room_type(data: RoomTypeIn, db: Session = Depends(get_db)) -> RoomTypeOut:
    fields = data.model_dump(exclude={"amenities"})
    room_type = RoomType(**fields, amenities=_get_or_create_amenities(db, data.amenities))
    db.add(room_type)
    return _save(db, room_type)


@router.put("/{room_type_id}", response_model=RoomTypeOut, dependencies=[Depends(require_admin)],
            summary="Replace a room type's details and price (admin)")
def update_room_type(room_type_id: int, data: RoomTypeIn, db: Session = Depends(get_db)) -> RoomTypeOut:
    room_type = db.get(RoomType, room_type_id)
    if room_type is None:
        raise NotFoundError("Room type not found.")
    for key, value in data.model_dump(exclude={"amenities"}).items():
        setattr(room_type, key, value)
    room_type.amenities = _get_or_create_amenities(db, data.amenities)
    # New prices apply to NEW bookings only: existing reservations keep the rate they were booked at
    return _save(db, room_type)


@router.delete("/{room_type_id}", status_code=status.HTTP_204_NO_CONTENT,
               dependencies=[Depends(require_admin)], summary="Stop selling a room type (admin)")
def deactivate_room_type(room_type_id: int, db: Session = Depends(get_db)) -> None:
    """A "soft delete": the room type is hidden from guests but kept, because past
    reservations still refer to it. Re-activate it with PUT and is_active=true."""
    room_type = db.get(RoomType, room_type_id)
    if room_type is None:
        raise NotFoundError("Room type not found.")
    room_type.is_active = False
    db.commit()
