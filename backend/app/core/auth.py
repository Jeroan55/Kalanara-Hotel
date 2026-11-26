"""FastAPI dependencies that protect endpoints.

File: backend/app/core/auth.py

Usage in a router:
    @router.get("/secret", dependencies=[Depends(require_staff)])
    def read_secret(...): ...
or, when the endpoint needs to know WHO is calling:
    def read_secret(user: User = Depends(require_admin)): ...
"""
from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.core.errors import ForbiddenError, UnauthorizedError
from app.core.security import SESSION_COOKIE, decode_access_token
from app.database.session import get_db
from app.models import User, UserRole


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    """Authentication: WHO is calling? (401 if we can't tell)"""
    token = request.cookies.get(SESSION_COOKIE)
    payload = decode_access_token(token) if token else None
    if payload is None:
        raise UnauthorizedError("Please log in to continue.")
    # Re-read the user on every request, so a deactivated account is locked out
    # immediately instead of when its token expires.
    user = db.get(User, int(payload["sub"]))
    if user is None or not user.is_active:
        raise UnauthorizedError("Your session is no longer valid. Please log in again.")
    return user


def require_role(*roles: UserRole):
    """Authorization: is this user ALLOWED to do this? (403 if not)"""
    def dependency(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise ForbiddenError("You don't have permission to do that.")
        return user
    return dependency


require_staff = require_role(UserRole.ADMIN, UserRole.STAFF)  # reservations, guests, room status
require_admin = require_role(UserRole.ADMIN)                  # room types, prices, deleting
