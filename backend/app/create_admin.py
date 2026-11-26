"""Create (or reset the password of) a staff account.

File: backend/app/create_admin.py

Usage:
  docker compose exec api python -m app.create_admin
      -> uses INITIAL_ADMIN_USERNAME / _EMAIL / _PASSWORD from .env
  docker compose exec api python -m app.create_admin --username dewi --email dewi@example.com --role staff
      -> asks for the password (typed invisibly)

Accounts are never created automatically on startup, so a production server
can't end up with a known default password.
"""
import argparse
import getpass
import os
import sys

from sqlalchemy import select

from app.core.config import get_settings
from app.core.security import hash_password
from app.database.session import SessionLocal
from app.models import User, UserRole

WEAK_PASSWORDS = {"change-me", "password", "admin", "123456", ""}
MIN_LENGTH = 10


def main() -> None:
    parser = argparse.ArgumentParser(description="Create or update a staff account.")
    parser.add_argument("--username", default=os.getenv("INITIAL_ADMIN_USERNAME"))
    parser.add_argument("--email", default=os.getenv("INITIAL_ADMIN_EMAIL"))
    parser.add_argument("--role", choices=[r.value for r in UserRole], default="admin")
    args = parser.parse_args()

    if not args.username or not args.email:
        sys.exit("Give --username and --email, or set INITIAL_ADMIN_USERNAME and INITIAL_ADMIN_EMAIL in .env")

    # Password from .env only for the default admin; otherwise ask, so it isn't saved in shell history
    password = os.getenv("INITIAL_ADMIN_PASSWORD") if args.username == os.getenv("INITIAL_ADMIN_USERNAME") else None
    if not password or password in WEAK_PASSWORDS:
        password = getpass.getpass(f"Password for {args.username} (min {MIN_LENGTH} characters): ")
    if password in WEAK_PASSWORDS or len(password) < MIN_LENGTH:
        sys.exit(f"Password too weak: use at least {MIN_LENGTH} characters and not a common word.")
    if get_settings().is_production and password == os.getenv("INITIAL_ADMIN_PASSWORD"):
        print("Warning: change this password after first login; it is stored in .env.")

    username = args.username.strip().lower()
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.username == username))
        if user is None:
            user = User(username=username, email=args.email.strip().lower(), role=UserRole(args.role),
                        hashed_password=hash_password(password))
            db.add(user)
            action = "Created"
        else:
            user.hashed_password = hash_password(password)
            user.role = UserRole(args.role)
            user.is_active = True
            action = "Updated"
        db.commit()
    print(f"{action} {args.role} account '{username}'.")


if __name__ == "__main__":
    main()
