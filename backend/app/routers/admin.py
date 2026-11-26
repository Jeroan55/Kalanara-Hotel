"""Staff dashboard data: statistics, room types (incl. inactive) and physical rooms.

File: backend/app/routers/admin.py
"""
from datetime import timedelta

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload, selectinload

from app.core.auth import require_admin, require_staff
from app.core.errors import ConflictError, ForbiddenError, NotFoundError
from app.database.session import get_db
from app.models import Room, RoomStatus, RoomType, User, UserRole
from app.schemas.dashboard import StatsOut
from app.schemas.room import RoomCreate, RoomOut, RoomTypeAdminOut, RoomUpdate
from app.services.availability_service import hotel_today, occupied_room_ids
from app.services.stats_service import dashboard_stats

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats", response_model=StatsOut, dependencies=[Depends(require_staff)],
            summary="Numbers and charts for the dashboard overview")
def get_stats(db: Session = Depends(get_db)) -> StatsOut:
    return StatsOut.model_validate(dashboard_stats(db), from_attributes=True)


@router.get("/room-types", response_model=list[RoomTypeAdminOut], dependencies=[Depends(require_staff)],
            summary="All room types, including inactive ones, with room counts")
def list_room_types_admin(db: Session = Depends(get_db)) -> list[RoomTypeAdminOut]:
    counts = dict(db.execute(select(Room.room_type_id, func.count(Room.id)).group_by(Room.room_type_id)).all())
    room_types = db.scalars(
        select(RoomType).options(selectinload(RoomType.amenities)).order_by(RoomType.base_price)
    ).all()
    result = []
    for rt in room_types:
        out = RoomTypeAdminOut.model_validate(rt)
        out.room_count = counts.get(rt.id, 0)
        result.append(out)
    return result


# ---------------- physical rooms ----------------
def _occupied_tonight_ids(db: Session) -> set[int]:
    today = hotel_today()
    return set(db.scalars(occupied_room_ids(today, today + timedelta(days=1))))


def _room_out(room: Room, occupied: set[int]) -> RoomOut:
    out = RoomOut.model_validate(room)
    out.occupied_tonight = room.id in occupied
    return out


@router.get("/rooms", response_model=list[RoomOut], dependencies=[Depends(require_staff)],
            summary="All physical rooms with tonight's occupancy")
def list_rooms(
    room_type_id: int | None = None,
    status_filter: RoomStatus | None = Query(None, alias="status"),
    db: Session = Depends(get_db),
) -> list[RoomOut]:
    stmt = select(Room).options(joinedload(Room.room_type)).order_by(Room.floor, Room.room_number)
    if room_type_id:
        stmt = stmt.where(Room.room_type_id == room_type_id)
    if status_filter:
        stmt = stmt.where(Room.status == status_filter)
    occupied = _occupied_tonight_ids(db)
    return [_room_out(room, occupied) for room in db.scalars(stmt)]


@router.post("/rooms", response_model=RoomOut, status_code=status.HTTP_201_CREATED,
             dependencies=[Depends(require_admin)], summary="Add a physical room (admin)")
def create_room(data: RoomCreate, db: Session = Depends(get_db)) -> RoomOut:
    if db.get(RoomType, data.room_type_id) is None:
        raise NotFoundError("Room type not found.", field="room_type_id")
    room = Room(**data.model_dump())
    db.add(room)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ConflictError(f"Room {data.room_number} already exists.", field="room_number") from None
    db.refresh(room)
    return _room_out(room, set())


@router.patch("/rooms/{room_id}", response_model=RoomOut, summary="Update a room (staff: status only)")
def update_room(room_id: int, data: RoomUpdate, db: Session = Depends(get_db),
                user: User = Depends(require_staff)) -> RoomOut:
    room = db.get(Room, room_id)
    if room is None:
        raise NotFoundError("Room not found.")
    changes = data.model_dump(exclude_unset=True)
    if set(changes) - {"status"} and user.role != UserRole.ADMIN:
        raise ForbiddenError("Only admins can change a room's number, floor or type.")
    if "room_type_id" in changes and db.get(RoomType, changes["room_type_id"]) is None:
        raise NotFoundError("Room type not found.", field="room_type_id")
    for key, value in changes.items():
        if value is not None:
            setattr(room, key, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ConflictError("That room number is already in use.", field="room_number") from None
    db.refresh(room)
    return _room_out(room, _occupied_tonight_ids(db))
