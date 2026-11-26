"""Tests for the public API: rooms, availability, reservations.

File: backend/tests/test_public_api.py
All requests run inside the rolled-back test transaction (see conftest.py).
"""
import re
from datetime import date, timedelta

import pytest

from app.models import Guest

CHECK_IN = date.today() + timedelta(days=60)   # safely in the future in any time zone
CHECK_OUT = CHECK_IN + timedelta(days=3)


def booking(room_type: str, **overrides) -> dict:
    body = {
        "room_type": room_type,
        "check_in": CHECK_IN.isoformat(),
        "check_out": CHECK_OUT.isoformat(),
        "number_of_guests": 2,
        "number_of_rooms": 1,
        "guest": {"full_name": "Ayu Lestari", "email": "Ayu@Example.com", "phone": "+62 812 3456 7890"},
        "special_requests": "High floor, please",
    }
    body.update(overrides)
    return body


def availability_for(client, slug: str, **params) -> dict:
    query = {"check_in": CHECK_IN, "check_out": CHECK_OUT, "guests": 2, "rooms": 1, "room_type": slug} | params
    response = client.get("/api/availability", params=query)
    assert response.status_code == 200, response.text
    return response.json()["results"][0]


# ---------------- rooms ----------------
def test_list_rooms_includes_amenity_names(client, small_hotel):
    rooms = client.get("/api/rooms").json()
    ours = next(r for r in rooms if r["slug"] == small_hotel.slug)
    assert ours["base_price"] == 1_000_000
    assert ours["amenities"] == [small_hotel.amenities[0].name]


@pytest.mark.parametrize("by", ["slug", "id"])
def test_get_room_by_slug_or_id(client, small_hotel, by):
    response = client.get(f"/api/rooms/{getattr(small_hotel, by)}")
    assert response.status_code == 200
    assert response.json()["slug"] == small_hotel.slug


def test_unknown_room_returns_404_in_standard_error_format(client):
    response = client.get("/api/rooms/no-such-room")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


# ---------------- availability ----------------
def test_availability_counts_only_sellable_rooms_and_prices_the_stay(client, small_hotel):
    result = availability_for(client, small_hotel.slug)
    assert result["available_rooms"] == 2          # the maintenance room is not sellable
    assert result["bookable"] is True
    assert result["total_price"] == 1_000_000 * 3  # 3 nights x 1 room


def test_party_too_big_for_one_room_is_not_bookable(client, small_hotel):
    assert availability_for(client, small_hotel.slug, guests=3)["bookable"] is False
    assert availability_for(client, small_hotel.slug, guests=3, rooms=2)["bookable"] is True


@pytest.mark.parametrize(("check_in", "check_out", "field"), [
    (CHECK_IN, CHECK_IN, "check_out"),                                   # zero nights
    (date.today() - timedelta(days=2), date.today(), "check_in"),        # in the past
    (CHECK_IN, CHECK_IN + timedelta(days=31), "check_out"),              # too long
])
def test_invalid_dates_are_rejected(client, check_in, check_out, field):
    response = client.get("/api/availability", params={"check_in": check_in, "check_out": check_out})
    assert response.status_code == 422
    assert response.json()["error"]["details"][0]["field"] == field


def test_malformed_date_is_a_validation_error(client):
    response = client.get("/api/availability", params={"check_in": "next friday", "check_out": "2026-12-01"})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


# ---------------- reservations ----------------
def test_create_reservation(client, small_hotel):
    response = client.post("/api/reservations", json=booking(small_hotel.slug))
    assert response.status_code == 201, response.text
    data = response.json()
    assert re.fullmatch(r"KLN-[A-HJKMNP-Z2-9]{6}", data["booking_reference"])
    assert data["status"] == "pending"
    assert data["nights"] == 3
    assert data["total_price"] == 3_000_000           # calculated by the server
    assert data["guest"]["email"] == "ayu@example.com"  # normalised to lower case
    assert "room_number" not in response.text           # internal detail stays internal
    # One of the two rooms is now taken
    assert availability_for(client, small_hotel.slug)["available_rooms"] == 1


def test_cannot_book_more_rooms_than_are_free(client, small_hotel):
    assert client.post("/api/reservations", json=booking(small_hotel.slug)).status_code == 201
    response = client.post("/api/reservations", json=booking(small_hotel.slug, number_of_rooms=2, number_of_guests=2))
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "not_available"


def test_fully_booked_then_free_again_on_checkout_day(client, small_hotel):
    for _ in range(2):
        assert client.post("/api/reservations", json=booking(small_hotel.slug)).status_code == 201
    assert availability_for(client, small_hotel.slug)["available_rooms"] == 0
    # Arriving on the day the others leave is fine
    after = {"check_in": CHECK_OUT, "check_out": CHECK_OUT + timedelta(days=2)}
    assert availability_for(client, small_hotel.slug, **after)["available_rooms"] == 2


def test_party_larger_than_capacity_is_rejected(client, small_hotel):
    response = client.post("/api/reservations", json=booking(small_hotel.slug, number_of_guests=3))
    assert response.status_code == 422
    assert response.json()["error"]["details"][0]["field"] == "number_of_guests"


@pytest.mark.parametrize("bad_guest", [
    {"full_name": "Ayu", "email": "not-an-email", "phone": "+62 812 3456 7890"},
    {"full_name": "A", "email": "ayu@example.com", "phone": "+62 812 3456 7890"},
    {"full_name": "Ayu", "email": "ayu@example.com", "phone": "call me"},
])
def test_invalid_guest_details_are_rejected(client, small_hotel, bad_guest):
    response = client.post("/api/reservations", json=booking(small_hotel.slug, guest=bad_guest))
    assert response.status_code == 422


def test_client_cannot_set_price_or_status(client, small_hotel):
    body = booking(small_hotel.slug, total_price=1, status="confirmed")
    data = client.post("/api/reservations", json=body).json()
    assert data["total_price"] == 3_000_000
    assert data["status"] == "pending"


def test_existing_guest_details_are_not_overwritten(client, small_hotel, db):
    client.post("/api/reservations", json=booking(small_hotel.slug))
    imposter = {"full_name": "Someone Else", "email": "ayu@example.com", "phone": "+62 800 000 0000"}
    client.post("/api/reservations", json=booking(small_hotel.slug, guest=imposter))
    guest = db.query(Guest).filter_by(email="ayu@example.com").one()
    assert guest.full_name == "Ayu Lestari"
    assert len(guest.reservations) == 2


def test_lookup_requires_matching_reference_and_email(client, small_hotel):
    ref = client.post("/api/reservations", json=booking(small_hotel.slug)).json()["booking_reference"]
    ok = client.get("/api/reservations/lookup", params={"reference": ref.lower(), "email": "AYU@example.com"})
    assert ok.status_code == 200
    assert ok.json()["booking_reference"] == ref
    wrong = client.get("/api/reservations/lookup", params={"reference": ref, "email": "other@example.com"})
    assert wrong.status_code == 404
