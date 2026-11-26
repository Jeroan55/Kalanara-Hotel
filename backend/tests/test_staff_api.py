"""Tests for the staff endpoints: reservations, guests, rooms, statistics.

File: backend/tests/test_staff_api.py
"""
from datetime import timedelta

import pytest

from app.services.availability_service import hotel_today
from tests.conftest import login_as

TODAY = hotel_today()
CHECK_IN = TODAY + timedelta(days=60)
CHECK_OUT = CHECK_IN + timedelta(days=2)


def book(client, slug, check_in=CHECK_IN, check_out=CHECK_OUT, email="ayu@example.com", name="Ayu Lestari", guests=2):
    response = client.post("/api/reservations", json={
        "room_type": slug, "check_in": check_in.isoformat(), "check_out": check_out.isoformat(),
        "number_of_guests": guests, "number_of_rooms": 1,
        "guest": {"full_name": name, "email": email, "phone": "+62 812 3456 7890"},
    })
    assert response.status_code == 201, response.text
    return response.json()


def find(client, reference):
    items = client.get("/api/reservations", params={"q": reference}).json()["items"]
    assert len(items) == 1
    return items[0]


def free_rooms(client, slug, check_in=CHECK_IN, check_out=CHECK_OUT):
    params = {"check_in": check_in, "check_out": check_out, "room_type": slug}
    return client.get("/api/availability", params=params).json()["results"][0]["available_rooms"]


@pytest.fixture
def staff_client(client, users):
    login_as(client, users["staff"])
    return client


# ---------------- reservations ----------------
def test_search_and_filter_reservations(staff_client, small_hotel):
    first = book(staff_client, small_hotel.slug, email="ayu@example.com")
    book(staff_client, small_hotel.slug, email="bayu@example.com", name="Bayu Pratama")

    found = find(staff_client, first["booking_reference"].lower())  # case-insensitive
    assert found["guest"]["email"] == "ayu@example.com"
    assert len(found["rooms"]) == 1                                   # staff see the room number

    by_name = staff_client.get("/api/reservations", params={"q": "bayu prat"}).json()
    assert by_name["total"] >= 1
    assert all("bayu" in r["guest"]["full_name"].lower() for r in by_name["items"])

    pending = staff_client.get("/api/reservations", params={"status": "pending", "check_in_from": CHECK_IN,
                                                            "check_in_to": CHECK_IN, "limit": 1}).json()
    assert pending["limit"] == 1 and len(pending["items"]) == 1 and pending["total"] >= 2


def test_confirm_then_cancel_releases_the_room(staff_client, small_hotel):
    res = find(staff_client, book(staff_client, small_hotel.slug)["booking_reference"])
    assert free_rooms(staff_client, small_hotel.slug) == 1

    confirmed = staff_client.patch(f"/api/reservations/{res['id']}/status", json={"status": "confirmed"})
    assert confirmed.json()["status"] == "confirmed"

    cancelled = staff_client.patch(f"/api/reservations/{res['id']}/status", json={"status": "cancelled"})
    assert cancelled.json()["status"] == "cancelled"
    assert free_rooms(staff_client, small_hotel.slug) == 2  # the room is bookable again


@pytest.mark.parametrize(("path", "final"), [
    (["confirmed"], "pending"),     # can't go backwards
    (["cancelled"], "confirmed"),   # cancelled is final
])
def test_invalid_status_changes_are_refused(staff_client, small_hotel, path, final):
    res = find(staff_client, book(staff_client, small_hotel.slug)["booking_reference"])
    for step in path:
        staff_client.patch(f"/api/reservations/{res['id']}/status", json={"status": step})
    response = staff_client.patch(f"/api/reservations/{res['id']}/status", json={"status": final})
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "invalid_transition"


def test_cannot_complete_before_check_out(staff_client, small_hotel):
    res = find(staff_client, book(staff_client, small_hotel.slug)["booking_reference"])
    staff_client.patch(f"/api/reservations/{res['id']}/status", json={"status": "confirmed"})
    response = staff_client.patch(f"/api/reservations/{res['id']}/status", json={"status": "completed"})
    assert response.status_code == 409


def test_edit_reservation(staff_client, small_hotel):
    res = find(staff_client, book(staff_client, small_hotel.slug, guests=1)["booking_reference"])
    ok = staff_client.put(f"/api/reservations/{res['id']}", json={"number_of_guests": 2, "special_requests": "Late arrival"})
    assert ok.json()["number_of_guests"] == 2
    assert ok.json()["special_requests"] == "Late arrival"
    too_many = staff_client.put(f"/api/reservations/{res['id']}", json={"number_of_guests": 3})
    assert too_many.status_code == 422


def test_only_admins_can_delete(client, users, small_hotel):
    login_as(client, users["staff"])
    res = find(client, book(client, small_hotel.slug)["booking_reference"])
    assert client.delete(f"/api/reservations/{res['id']}").status_code == 403
    login_as(client, users["admin"])
    assert client.delete(f"/api/reservations/{res['id']}").status_code == 204
    assert client.get(f"/api/reservations/{res['id']}").status_code == 404


# ---------------- guests ----------------
def test_guest_search_history_and_update(staff_client, small_hotel):
    book(staff_client, small_hotel.slug, email="citra@example.com", name="Citra Wulandari")
    book(staff_client, small_hotel.slug, email="citra@example.com", name="Citra Wulandari")
    book(staff_client, small_hotel.slug, check_in=CHECK_OUT, check_out=CHECK_OUT + timedelta(days=1),
         email="dewi@example.com", name="Dewi Anggraini")

    page = staff_client.get("/api/guests", params={"q": "citra"}).json()
    guest = next(g for g in page["items"] if g["email"] == "citra@example.com")
    assert guest["reservation_count"] == 2

    detail = staff_client.get(f"/api/guests/{guest['id']}").json()
    assert len(detail["reservations"]) == 2

    fixed = staff_client.put(f"/api/guests/{guest['id']}",
                             json={"full_name": "Citra W. Santoso", "email": "Citra.New@Example.com", "phone": "+62 811 111 111"})
    assert fixed.json()["email"] == "citra.new@example.com"

    clash = staff_client.put(f"/api/guests/{guest['id']}",
                             json={"full_name": "Citra", "email": "dewi@example.com", "phone": "+62 811 111 111"})
    assert clash.status_code == 409


# ---------------- room types (admin) ----------------
def test_admin_manages_room_types(client, users):
    login_as(client, users["admin"])
    body = {"slug": "garden-room", "name": "Garden Room", "description": "Opens onto the garden.",
            "capacity": 2, "bed_configuration": "1 queen bed", "room_size_sqm": 28, "base_price": 1250000,
            "amenities": ["Garden terrace", "Rain shower", "Rain shower"]}
    created = client.post("/api/rooms", json=body)
    assert created.status_code == 201, created.text
    room_type = created.json()
    assert room_type["amenities"] == ["Garden terrace", "Rain shower"]  # duplicates removed

    assert client.post("/api/rooms", json=body).status_code == 409    # slug already used

    updated = client.put(f"/api/rooms/{room_type['id']}", json=body | {"base_price": 1350000})
    assert updated.json()["base_price"] == 1350000

    assert client.delete(f"/api/rooms/{room_type['id']}").status_code == 204
    public_slugs = [rt["slug"] for rt in client.get("/api/rooms").json()]
    assert "garden-room" not in public_slugs                           # hidden from guests
    admin_list = client.get("/api/admin/room-types").json()
    assert any(rt["slug"] == "garden-room" and rt["is_active"] is False for rt in admin_list)


# ---------------- physical rooms ----------------
def test_staff_can_change_room_status_but_not_number(staff_client, small_hotel):
    room = staff_client.get("/api/admin/rooms", params={"room_type_id": small_hotel.id}).json()[0]
    ok = staff_client.patch(f"/api/admin/rooms/{room['id']}", json={"status": "maintenance"})
    assert ok.json()["status"] == "maintenance"
    assert staff_client.patch(f"/api/admin/rooms/{room['id']}", json={"room_number": "X1"}).status_code == 403


def test_rooms_show_tonights_occupancy(staff_client, small_hotel):
    book(staff_client, small_hotel.slug, check_in=TODAY, check_out=TODAY + timedelta(days=1))
    rooms = staff_client.get("/api/admin/rooms", params={"room_type_id": small_hotel.id}).json()
    assert sum(r["occupied_tonight"] for r in rooms) == 1


# ---------------- dashboard ----------------
def test_dashboard_stats(staff_client, small_hotel):
    book(staff_client, small_hotel.slug, check_in=TODAY, check_out=TODAY + timedelta(days=2))
    stats = staff_client.get("/api/admin/stats").json()
    counts = stats["reservations"]
    assert counts["total"] == counts["pending"] + counts["confirmed"] + counts["cancelled"] + counts["completed"]
    assert stats["arrivals_today"] >= 1
    assert stats["rooms"]["occupied_tonight"] >= 1
    assert stats["rooms"]["available_tonight"] == stats["rooms"]["sellable"] - stats["rooms"]["occupied_tonight"]
    assert len(stats["occupancy_next_14_days"]) == 14
    assert 0 <= stats["occupancy_next_14_days"][0]["occupancy_rate"] <= 100
    assert len(stats["recent_reservations"]) <= 5
