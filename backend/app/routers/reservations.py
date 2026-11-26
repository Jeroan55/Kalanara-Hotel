"""Public reservation endpoints.

File: backend/app/routers/reservations.py
Staff endpoints (list, update, change status, delete) are added in Phase 5, behind login.
"""
from fastapi import APIRouter, Depends, Query, status
from pydantic import EmailStr
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.database.session import get_db
from app.models import Guest, Reservation
from app.schemas.reservation import ReservationCreate, ReservationOut
from app.services.booking_service import create_reservation

router = APIRouter(prefix="/reservations", tags=["reservations"])


@router.post("", response_model=ReservationOut, status_code=status.HTTP_201_CREATED,
             summary="Request a reservation (status: pending)")
def request_reservation(data: ReservationCreate, db: Session = Depends(get_db)) -> ReservationOut:
    reservation = create_reservation(db, data)
    return ReservationOut.model_validate(reservation)


@router.get("/lookup", response_model=ReservationOut, summary="Find your booking by reference and email")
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
