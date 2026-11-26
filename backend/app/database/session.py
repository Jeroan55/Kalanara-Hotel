"""Database engine and per-request sessions.

File: backend/app/database/session.py

- The *engine* manages a pool of connections to PostgreSQL. One per app.
- A *session* is one unit of work (usually one HTTP request). FastAPI gets a
  fresh session from `get_db()` for each request and closes it afterwards.
"""
from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings

engine = create_engine(
    get_settings().database_url,
    pool_pre_ping=True,  # test connections before use, so a DB restart doesn't break requests
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db() -> Iterator[Session]:
    """FastAPI dependency: yields a session and always closes it, even on errors."""
    with SessionLocal() as session:
        yield session
