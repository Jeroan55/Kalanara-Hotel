"""Staff operations on reservations: search, status changes, edits.

File: backend/app/services/reservation_admin_service.py

Status changes follow a fixed set of allowed transitions ("state machine"):

    pending ──► confirmed ──► completed
       │            │
       └────────────┴──► cancelled

Cancelling releases the assigned rooms (is_active = False), so they can be
booked again immediately.
"""
from datetime import date

from sqlalchemy import Select, func, or_, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.core.errors import ConflictError, NotFoundError, ValidationFailed
from app.models import Guest, Reservation, ReservationRoom, ReservationStatus
from app.schemas.reservation import ReservationUpdate
from app.services.availability_service import hotel_today

S = ReservationStatus
ALLOWED_TRANSITIONS: dict[ReservationStatus, set[ReservationStatus]] = {
    S.PENDING: {S.CONFIRMED, S.CANCELLED},
    S.CONFIRMED: {S.CANCELLED, S.COMPLETED},
    S.CANCELLED: set(),   # final
    S.COMPLETED: set(),   # final
}

SORTS = {
    "created_desc": Reservation.created_at.desc(),
    "check_in_asc": Reservation.check_in.asc(),
    "check_in_desc": Reservation.check_in.desc(),
}


def _with_details(stmt: Select) -> Select:
    """Load guest, room type and assigned rooms up front (avoids one query per row)."""
    return stmt.options(
        joinedload(Reservation.guest),
        joinedload(Reservation.room_type),
        selectinload(Reservation.rooms).joinedload(ReservationRoom.room),
    )


def get_reservation_or_404(db: Session, reservation_id: int) -> Reservation:
    reservation = db.scalar(_with_details(select(Reservation).where(Reservation.id == reservation_id)))
    if reservation is None:
        raise NotFoundError("Reservation not found.")
    return reservation


def list_reservations(
    db: Session, *, status: ReservationStatus | None = None, check_in_from: date | None = None,
    check_in_to: date | None = None, q: str | None = None, sort: str = "created_desc",
    limit: int = 20, offset: int = 0,
) -> tuple[list[Reservation], int]:
    stmt = select(Reservation).join(Reservation.guest)
    if status:
        stmt = stmt.where(Reservation.status == status)
    if check_in_from:
        stmt = stmt.where(Reservation.check_in >= check_in_from)
    if check_in_to:
        stmt = stmt.where(Reservation.check_in <= check_in_to)
    if q and q.strip():
        term = q.strip()
        # autoescape: a search for "50%" looks for the text "50%", not "50 followed by anything"
        stmt = stmt.where(or_(
            Reservation.booking_reference.icontains(term, autoescape=True),
            Guest.full_name.icontains(term, autoescape=True),
            Guest.email.icontains(term, autoescape=True),
        ))

    total = db.scalar(select(func.count()).select_from(stmt.subquery()))
    items = db.scalars(
        _with_details(stmt).order_by(SORTS.get(sort, SORTS["created_desc"]), Reservation.id.desc())
        .limit(limit).offset(offset)
    ).unique().all()
    return list(items), total or 0


def change_status(db: Session, reservation: Reservation, new_status: ReservationStatus) -> Reservation:
    if new_status == reservation.status:
        return reservation  # nothing to do; repeating a request is harmless ("idempotent")
    if new_status not in ALLOWED_TRANSITIONS[reservation.status]:
        raise ConflictError(
            f"A {reservation.status.value} reservation can't be changed to {new_status.value}.",
            code="invalid_transition",
        )
    if new_status == S.COMPLETED and reservation.check_out > hotel_today():
        raise ConflictError("A reservation can only be completed on or after its check-out day.",
                            code="invalid_transition")

    reservation.status = new_status
    if new_status == S.CANCELLED:
        for assigned in reservation.rooms:
            assigned.is_active = False  # frees the rooms for new bookings
    db.commit()
    return get_reservation_or_404(db, reservation.id)


def update_reservation(db: Session, reservation: Reservation, data: ReservationUpdate) -> Reservation:
    changed = data.model_fields_set  # only fields the client actually sent
    if "number_of_guests" in changed and data.number_of_guests is not None:
        if reservation.status in (S.CANCELLED, S.COMPLETED):
            raise ConflictError(f"A {reservation.status.value} reservation can't be changed.")
        capacity = reservation.room_type.capacity * reservation.number_of_rooms
        if data.number_of_guests > capacity:
            raise ValidationFailed(
                f"{reservation.number_of_rooms} × {reservation.room_type.name} sleeps up to {capacity} guests.",
                field="number_of_guests",
            )
        if data.number_of_guests < reservation.number_of_rooms:
            raise ValidationFailed("Each room needs at least one guest.", field="number_of_guests")
        reservation.number_of_guests = data.number_of_guests
    if "special_requests" in changed:
        reservation.special_requests = data.special_requests or None
    db.commit()
    return get_reservation_or_404(db, reservation.id)
