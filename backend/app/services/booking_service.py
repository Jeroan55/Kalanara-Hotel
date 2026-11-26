"""Creating reservations safely.

File: backend/app/services/booking_service.py

The flow, all inside ONE database transaction:
  1. validate dates, room type and party size
  2. lock N free rooms of that type (SELECT ... FOR UPDATE SKIP LOCKED)
  3. find or create the guest
  4. insert the reservation + its reservation_rooms
  5. commit

If two requests still collide (the exclusion constraint fires, or the random
booking reference already exists), the attempt is rolled back to a SAVEPOINT
and retried with fresh data.
"""
import logging
import secrets

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import ConflictError, NotFoundError, ValidationFailed
from app.models import Guest, Reservation, ReservationRoom, ReservationStatus, RoomType
from app.schemas.reservation import GuestIn, ReservationCreate
from app.services.availability_service import find_free_rooms, stay_range, validate_stay

logger = logging.getLogger(__name__)

# No 0/O, 1/I/L: references are read aloud over the phone
REFERENCE_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
MAX_ATTEMPTS = 3
# Collisions that are worth simply trying again
RETRYABLE_CONSTRAINTS = ("no_overlapping_stays", "uq_reservations_booking_reference", "uq_guests_email")


def generate_booking_reference() -> str:
    """e.g. KLN-7K3M9Q. `secrets` (not `random`) so references can't be predicted."""
    return "KLN-" + "".join(secrets.choice(REFERENCE_ALPHABET) for _ in range(6))


def get_or_create_guest(db: Session, data: GuestIn) -> Guest:
    """Reuse the guest record for this email. Existing details are NOT overwritten
    by a public booking, so nobody can change another guest's name by booking
    with their email (docs/decisions.md, ADR-009)."""
    guest = db.scalar(select(Guest).where(Guest.email == data.email))
    if guest is None:
        guest = Guest(full_name=data.full_name, email=data.email, phone=data.phone)
        db.add(guest)
    return guest


def create_reservation(db: Session, data: ReservationCreate) -> Reservation:
    nights = validate_stay(data.check_in, data.check_out)

    room_type = db.scalar(
        select(RoomType).where(RoomType.slug == data.room_type, RoomType.is_active.is_(True))
    )
    if room_type is None:
        raise NotFoundError("That room type doesn't exist.", field="room_type")
    if data.number_of_guests < data.number_of_rooms:
        raise ValidationFailed("Each room needs at least one guest.", field="number_of_guests")
    if data.number_of_guests > room_type.capacity * data.number_of_rooms:
        raise ValidationFailed(
            f"A {room_type.name} sleeps up to {room_type.capacity} guests. Please add another room.",
            field="number_of_guests",
        )

    rate = room_type.base_price
    total = rate * nights * data.number_of_rooms

    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            # SAVEPOINT: if anything inside fails, only this attempt is undone
            with db.begin_nested():
                rooms = find_free_rooms(db, room_type.id, data.check_in, data.check_out, data.number_of_rooms)
                if len(rooms) < data.number_of_rooms:
                    raise ConflictError(
                        f"Sorry, there aren't enough {room_type.name}s left for those dates.",
                        code="not_available",
                    )
                reservation = Reservation(
                    booking_reference=generate_booking_reference(),
                    guest=get_or_create_guest(db, data.guest),
                    room_type=room_type,
                    check_in=data.check_in,
                    check_out=data.check_out,
                    number_of_guests=data.number_of_guests,
                    number_of_rooms=data.number_of_rooms,
                    total_price=total,
                    status=ReservationStatus.PENDING,
                    special_requests=data.special_requests or None,
                )
                reservation.rooms = [
                    ReservationRoom(room=room, stay=stay_range(data.check_in, data.check_out), nightly_rate=rate)
                    for room in rooms
                ]
                db.add(reservation)
                db.flush()  # send the INSERTs now, so constraint errors happen inside the savepoint
        except IntegrityError as exc:
            message = str(exc.orig)
            retryable = any(name in message for name in RETRYABLE_CONSTRAINTS)
            if retryable and attempt < MAX_ATTEMPTS:
                logger.info("Booking collision (attempt %s), retrying: %s", attempt, message.splitlines()[0])
                continue
            if "no_overlapping_stays" in message:
                raise ConflictError(
                    f"Sorry, there aren't enough {room_type.name}s left for those dates.",
                    code="not_available",
                ) from exc
            raise
        else:
            db.commit()
            db.refresh(reservation)  # load database-generated values such as created_at
            logger.info("Reservation %s created (%s x %s, %s nights)",
                        reservation.booking_reference, data.number_of_rooms, room_type.slug, nights)
            return reservation

    raise ConflictError("We couldn't complete the booking. Please try again.", code="not_available")
