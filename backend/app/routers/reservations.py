"""Reservation endpoints.

File: backend/app/routers/reservations.py

Public:  POST "" (request a booking), GET /lookup (find your own booking)
Staff:   list/search, view, edit, change status
Admin:   delete
"""
import logging
from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, Query, status
from pydantic import EmailStr
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.auth import require_admin, require_staff
from app.core.errors import NotFoundError
from app.core.rate_limit import BOOKINGS_PER_IP, LOOKUPS_PER_IP, rate_limit
from app.database.session import get_db
from app.models import Guest, Reservation, ReservationStatus, User
from app.schemas.reservation import (ReservationAdminOut, ReservationCreate, ReservationOut,
                                     ReservationPage, ReservationUpdate, StatusUpdate)
from app.services import reservation_admin_service as admin_service
from app.services.booking_service import create_reservation

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/reservations", tags=["reservations"])


@router.post("", response_model=ReservationOut, status_code=status.HTTP_201_CREATED,
             summary="Request a reservation (status: pending)",
             dependencies=[Depends(rate_limit("booking", *BOOKINGS_PER_IP))])
def request_reservation(data: ReservationCreate, db: Session = Depends(get_db)) -> ReservationOut:
    reservation = create_reservation(db, data)
    return ReservationOut.model_validate(reservation)


@router.get("/lookup", response_model=ReservationOut, summary="Find your booking by reference and email",
            dependencies=[Depends(rate_limit("lookup", *LOOKUPS_PER_IP))])
def lookup_reservation(
    reference: str = Query(min_length=6, max_length=12, examples=["KLN-7K3M9Q"]),
    email: EmailStr = Query(examples=["ayu@example.com"]),
    db: Session = Depends(get_db),
) -> ReservationOut:
    # Both must match. The same message for "wrong reference" and "wrong email"
    # avoids telling a stranger which references exist.
    reservation = db.scalar(
        select(Reservation)
        .join(Guest)
        .where(Reservation.booking_reference == reference.strip().upper(), Guest.email == email.lower())
    )
    if reservation is None:
        raise NotFoundError("We couldn't find a booking with that reference and email.")
    return ReservationOut.model_validate(reservation)


# ---------------- staff endpoints (Phase 5) ----------------
@router.get("", response_model=ReservationPage, dependencies=[Depends(require_staff)],
            summary="List and search reservations (staff)")
def list_reservations(
    status_filter: ReservationStatus | None = Query(None, alias="status"),
    check_in_from: date | None = None,
    check_in_to: date | None = None,
    q: str | None = Query(None, max_length=100, description="Booking reference, guest name or email"),
    sort: Literal["created_desc", "check_in_asc", "check_in_desc"] = "created_desc",
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
) -> ReservationPage:
    items, total = admin_service.list_reservations(
        db, status=status_filter, check_in_from=check_in_from, check_in_to=check_in_to,
        q=q, sort=sort, limit=limit, offset=offset,
    )
    return ReservationPage(items=[ReservationAdminOut.model_validate(r) for r in items],
                           total=total, limit=limit, offset=offset)


@router.get("/{reservation_id}", response_model=ReservationAdminOut, dependencies=[Depends(require_staff)],
            summary="One reservation (staff)")
def get_reservation(reservation_id: int, db: Session = Depends(get_db)) -> ReservationAdminOut:
    return ReservationAdminOut.model_validate(admin_service.get_reservation_or_404(db, reservation_id))


@router.put("/{reservation_id}", response_model=ReservationAdminOut, dependencies=[Depends(require_staff)],
            summary="Edit guest count or special requests (staff)")
def update_reservation(reservation_id: int, data: ReservationUpdate,
                       db: Session = Depends(get_db)) -> ReservationAdminOut:
    reservation = admin_service.get_reservation_or_404(db, reservation_id)
    return ReservationAdminOut.model_validate(admin_service.update_reservation(db, reservation, data))


@router.patch("/{reservation_id}/status", response_model=ReservationAdminOut,
              summary="Confirm, cancel or complete a reservation (staff)")
def change_reservation_status(reservation_id: int, data: StatusUpdate, db: Session = Depends(get_db),
                              user: User = Depends(require_staff)) -> ReservationAdminOut:
    reservation = admin_service.get_reservation_or_404(db, reservation_id)
    old = reservation.status
    updated = admin_service.change_status(db, reservation, data.status)
    # An audit trail: who changed what, and when (the log line carries the time)
    logger.info("%s changed %s from %s to %s", user.username, updated.booking_reference, old.value, data.status.value)
    return ReservationAdminOut.model_validate(updated)


@router.delete("/{reservation_id}", status_code=status.HTTP_204_NO_CONTENT,
               summary="Permanently delete a reservation (admin)")
def delete_reservation(reservation_id: int, db: Session = Depends(get_db),
                       user: User = Depends(require_admin)) -> None:
    """For removing test or duplicate data. Normal workflow is to CANCEL, which keeps history."""
    reservation = admin_service.get_reservation_or_404(db, reservation_id)
    logger.warning("%s deleted reservation %s", user.username, reservation.booking_reference)
    db.delete(reservation)
    db.commit()
