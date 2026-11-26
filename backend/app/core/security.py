"""Passwords and login sessions.

File: backend/app/core/security.py

Passwords: hashed with Argon2id, a slow, memory-hard algorithm designed to
make stolen hashes expensive to crack. The plain password is never stored.

Sessions: after login the API issues a signed JWT (JSON Web Token) and puts it
in an httpOnly cookie:
  - httpOnly       -> JavaScript can't read it, so an XSS bug can't steal it
  - SameSite=Strict -> the browser won't send it with requests from other sites (CSRF protection)
  - Secure (prod)  -> only sent over HTTPS
  - Path=/api      -> only sent to the API, not to every page request
The signature (made with API_SECRET_KEY) means nobody can forge or edit a token.
"""
from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError
from fastapi import Response

from app.core.config import get_settings

SESSION_COOKIE = "kalanara_session"
ALGORITHM = "HS256"

_hasher = PasswordHasher()  # Argon2id with the library's recommended parameters

# Used when a username doesn't exist, so a failed login takes the same time
# either way and an attacker can't discover valid usernames by timing.
DUMMY_HASH = _hasher.hash("not-a-real-password")


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return _hasher.verify(password_hash, password)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def create_access_token(user_id: int, role: str) -> str:
    settings = get_settings()
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),  # "subject": who this token belongs to
        "role": role,
        "iat": now,           # issued at
        "exp": now + timedelta(minutes=settings.access_token_expire_minutes),  # expires
    }
    return jwt.encode(payload, settings.api_secret_key.get_secret_value(), algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict | None:
    """Return the token's contents, or None if it's forged, edited or expired."""
    try:
        return jwt.decode(
            token,
            get_settings().api_secret_key.get_secret_value(),
            algorithms=[ALGORITHM],  # never let the token choose its own algorithm
            options={"require": ["exp", "sub"]},
        )
    except jwt.PyJWTError:
        return None


def set_session_cookie(response: Response, token: str) -> None:
    settings = get_settings()
    response.set_cookie(
        SESSION_COOKIE,
        token,
        max_age=settings.access_token_expire_minutes * 60,
        httponly=True,
        secure=settings.is_production,
        samesite="strict",
        path="/api",
    )


def clear_session_cookie(response: Response) -> None:
    settings = get_settings()
    response.delete_cookie(SESSION_COOKIE, path="/api", httponly=True,
                           secure=settings.is_production, samesite="strict")
