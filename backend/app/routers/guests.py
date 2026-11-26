"""Guest records for staff.

File: backend/app/routers/guests.py
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.core.auth import require_staff
from app.core.errors import ConflictError, NotFoundError
from app.database.session import get_db
from app.models import Guest, Reservation
from app.schemas.guest import GuestDetail, GuestListItem, GuestPage, GuestUpdate

router = APIRouter(prefix="/guests", tags=["guests"], dependencies=[Depends(require_staff)])


@router.get("", response_model=GuestPage, summary="Search guests")
def list_guests(
    q: str | None = Query(None, max_length=100, description="Name, email or phone"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
) -> GuestPage:
    # One query: each guest with their number of reservations and latest check-in
    stmt = (
        select(Guest, func.count(Reservation.id).label("reservation_count"),
               func.max(Reservation.check_in).label("last_check_in"))
        .outerjoin(Reservation, Reservation.guest_id == Guest.id)
        .group_by(Guest.id)
    )
    if q and q.strip():
        term = q.strip()
        stmt = stmt.where(or_(Guest.full_name.icontains(term, autoescape=True),
                              Guest.email.icontains(term, autoescape=True),
                              Guest.phone.icontains(term, autoescape=True)))
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    rows = db.execute(stmt.order_by(Guest.created_at.desc(), Guest.id.desc()).limit(limit).offset(offset)).all()
    items = [
        GuestListItem(id=g.id, full_name=g.full_name, email=g.email, phone=g.phone, created_at=g.created_at,
                      reservation_count=count, last_check_in=last)
        for g, count, last in rows
    ]
    return GuestPage(items=items, total=total, limit=limit, offset=offset)


def _guest_detail(db: Session, guest_id: int) -> GuestDetail:
    guest = db.scalar(
        select(Guest).where(Guest.id == guest_id)
        .options(selectinload(Guest.reservations).joinedload(Reservation.room_type))
    )
    if guest is None:
        raise NotFoundError("Guest not found.")
    detail = GuestDetail.model_validate(guest)
    detail.reservations.sort(key=lambda r: r.check_in, reverse=True)
    return detail


@router.get("/{guest_id}", response_model=GuestDetail, summary="A guest and their reservation history")
def get_guest(guest_id: int, db: Session = Depends(get_db)) -> GuestDetail:
    return _guest_detail(db, guest_id)


@router.put("/{guest_id}", response_model=GuestDetail, summary="Correct a guest's details")
def update_guest(guest_id: int, data: GuestUpdate, db: Session = Depends(get_db)) -> GuestDetail:
    guest = db.get(Guest, guest_id)
    if guest is None:
        raise NotFoundError("Guest not found.")
    guest.full_name, guest.email, guest.phone = data.full_name, data.email, data.phone
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ConflictError("Another guest already uses that email address.", field="email") from None
    return _guest_detail(db, guest_id)
