"""Tests for login, sessions and permissions.

File: backend/tests/test_auth.py
"""
from datetime import datetime, timedelta, timezone

import jwt

from app.core.config import get_settings
from app.core.security import SESSION_COOKIE, create_access_token
from tests.conftest import login_as


def test_login_sets_secure_session_cookie(client, users):
    response = login_as(client, users["admin"])
    assert response.status_code == 200
    assert response.json()["role"] == "admin"
    assert "hashed_password" not in response.text
    cookie = response.headers["set-cookie"].lower()
    assert f"{SESSION_COOKIE}=" in cookie
    assert "httponly" in cookie
    assert "samesite=strict" in cookie
    assert "path=/api" in cookie
    assert client.get("/api/auth/me").json()["username"] == users["admin"].username


def test_wrong_password_and_unknown_user_get_the_same_answer(client, users):
    wrong = login_as(client, users["admin"], password="not-the-password")
    unknown = client.post("/api/auth/login", json={"username": "nobody-here", "password": "whatever-123"})
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json()  # no hint about which part was wrong


def test_username_is_case_insensitive(client, users):
    response = client.post("/api/auth/login",
                           json={"username": users["staff"].username.upper(), "password": "correct-horse-battery-staple"})
    assert response.status_code == 200


def test_staff_endpoints_require_login(client):
    for path in ("/api/auth/me", "/api/reservations", "/api/guests", "/api/admin/stats", "/api/admin/rooms"):
        response = client.get(path)
        assert response.status_code == 401, path
        assert response.json()["error"]["code"] == "not_authenticated"


def test_tampered_token_is_rejected(client, users):
    login_as(client, users["staff"])
    token = client.cookies.get(SESSION_COOKIE)
    payload = jwt.decode(token, options={"verify_signature": False})
    payload["role"] = "admin"  # try to promote ourselves without the secret key
    forged = jwt.encode(payload, "a-guessed-secret-key-that-is-long-enough", algorithm="HS256")
    client.cookies.clear()
    client.cookies.set(SESSION_COOKIE, forged)
    assert client.get("/api/auth/me").status_code == 401


def test_expired_token_is_rejected(client, users):
    expired = jwt.encode(
        {"sub": str(users["admin"].id), "role": "admin", "exp": datetime.now(timezone.utc) - timedelta(minutes=1)},
        get_settings().api_secret_key.get_secret_value(), algorithm="HS256",
    )
    client.cookies.set(SESSION_COOKIE, expired)
    assert client.get("/api/auth/me").status_code == 401


def test_deactivated_user_is_locked_out_immediately(client, users, db):
    login_as(client, users["staff"])
    users["staff"].is_active = False
    db.flush()
    assert client.get("/api/auth/me").status_code == 401


def test_staff_cannot_use_admin_only_endpoints(client, users):
    login_as(client, users["staff"])
    assert client.get("/api/reservations").status_code == 200       # staff: allowed
    response = client.post("/api/rooms", json={})                     # admin only
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "forbidden"


def test_logout_ends_the_session(client, users):
    login_as(client, users["admin"])
    assert client.post("/api/auth/logout").status_code == 204
    assert client.get("/api/auth/me").status_code == 401


def test_token_for_deleted_user_is_rejected(client):
    client.cookies.set(SESSION_COOKIE, create_access_token(user_id=999_999_999, role="admin"))
    assert client.get("/api/auth/me").status_code == 401
