"""Availability search.

File: backend/app/routers/availability.py
Example: GET /api/availability?check_in=2026-12-10&check_out=2026-12-13&guests=2&rooms=1
"""
from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.availability import AvailabilityOut
from app.services.availability_service import check_availability

router = APIRouter(tags=["availability"])


@router.get("/availability", response_model=AvailabilityOut, summary="Free rooms and prices for a stay")
def get_availability(
    check_in: date = Query(description="First night, YYYY-MM-DD"),
    check_out: date = Query(description="Departure day, YYYY-MM-DD"),
    guests: int = Query(2, ge=1, le=40),
    rooms: int = Query(1, ge=1, le=10),
    room_type: str | None = Query(None, max_length=80, description="Optional room type slug"),
    db: Session = Depends(get_db),
) -> AvailabilityOut:
    result = check_availability(db, check_in, check_out, guests, rooms, room_type)
    return AvailabilityOut.model_validate(result, from_attributes=True)
