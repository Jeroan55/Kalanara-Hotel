"""Tests for rate limiting and security headers.

File: backend/tests/test_security.py
"""
from datetime import date, timedelta

from tests.conftest import TEST_PASSWORD, login_as


def test_security_headers_on_api_responses(client):
    response = client.get("/api/health")
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert response.headers["content-security-policy"] == "default-src 'none'; frame-ancestors 'none'"
    assert "server" not in response.headers or "uvicorn" not in response.headers["server"]


def test_private_responses_are_not_cached(client, users):
    login_as(client, users["staff"])
    assert client.get("/api/reservations").headers["cache-control"] == "no-store"
    assert "cache-control" not in client.get("/api/rooms").headers  # public data may be cached


def test_swagger_docs_still_load(client):
    response = client.get("/api/docs")
    assert response.status_code == 200
    assert "content-security-policy" not in response.headers


def test_login_locks_after_five_wrong_passwords(client, users):
    for _ in range(5):
        assert login_as(client, users["staff"], password="wrong-password").status_code == 401
    blocked = login_as(client, users["staff"])  # even the RIGHT password is refused now
    assert blocked.status_code == 429
    assert blocked.json()["error"]["code"] == "rate_limited"
    assert int(blocked.headers["retry-after"]) > 0
    # Another account isn't affected by someone guessing this one
    assert login_as(client, users["admin"]).status_code == 200


def test_successful_logins_do_not_count_as_failures(client, users):
    for _ in range(6):
        assert login_as(client, users["admin"], password=TEST_PASSWORD).status_code == 200


def test_too_many_login_attempts_from_one_address(client):
    codes = [client.post("/api/auth/login", json={"username": f"user{i}", "password": "x"}).status_code for i in range(21)]
    assert codes[:20] == [401] * 20
    assert codes[20] == 429


def test_booking_spam_is_limited(client, small_hotel):
    check_in = date.today() + timedelta(days=60)
    body = {"room_type": small_hotel.slug, "check_in": check_in.isoformat(),
            "check_out": (check_in + timedelta(days=1)).isoformat(), "number_of_guests": 1,
            "guest": {"full_name": "Spam Bot", "email": "spam@example.com", "phone": "+62 800 000 0000"}}
    codes = [client.post("/api/reservations", json=body).status_code for _ in range(11)]
    assert 429 not in codes[:10]       # 10 attempts allowed (most fail: only 2 rooms exist)
    assert codes[10] == 429


def test_reference_guessing_is_limited(client):
    params = {"reference": "KLN-AAAAAA", "email": "a@example.com"}
    codes = [client.get("/api/reservations/lookup", params=params).status_code for _ in range(31)]
    assert codes[:30] == [404] * 30
    assert codes[30] == 429
