"""Staff login, logout and "who am I".

File: backend/app/routers/auth.py
"""
import logging

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.auth import get_current_user
from app.core.errors import UnauthorizedError
from app.core.security import (DUMMY_HASH, clear_session_cookie, create_access_token,
                               set_session_cookie, verify_password)
from app.database.session import get_db
from app.models import User
from app.schemas.auth import LoginIn, UserOut

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=UserOut, summary="Log in (sets a secure session cookie)")
def login(data: LoginIn, response: Response, db: Session = Depends(get_db)) -> UserOut:
    username = data.username.strip().lower()
    user = db.scalar(select(User).where(User.username == username))
    # Always run the (slow) password check, even for unknown usernames, so the
    # response time doesn't reveal which usernames exist.
    password_ok = verify_password(data.password, user.hashed_password if user else DUMMY_HASH)
    if user is None or not password_ok or not user.is_active:
        logger.warning("Failed login for username %r", username)
        # One vague message for every failure: don't tell attackers which part was wrong
        raise UnauthorizedError("Incorrect username or password.", code="invalid_credentials")

    set_session_cookie(response, create_access_token(user.id, user.role.value))
    logger.info("User %s logged in", user.username)
    return UserOut.model_validate(user)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT, summary="Log out")
def logout(response: Response) -> None:
    clear_session_cookie(response)


@router.get("/me", response_model=UserOut, summary="The logged-in user")
def me(user: User = Depends(get_current_user)) -> UserOut:
    return UserOut.model_validate(user)
