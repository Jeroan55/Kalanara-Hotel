"""Shared test fixtures.

File: backend/tests/conftest.py

The `db` fixture gives each test a session inside a transaction that is
ROLLED BACK afterwards, so tests can insert anything without leaving data
behind in your development database. Requires the migrations to have been
applied (`alembic upgrade head`).
"""
from collections.abc import Iterator

import pytest
from sqlalchemy.orm import Session

from app.database.session import engine


@pytest.fixture
def db() -> Iterator[Session]:
    connection = engine.connect()
    outer = connection.begin()
    # "create_savepoint": session.commit()/rollback() inside a test only affect a
    # SAVEPOINT, never the outer transaction, which we always roll back below.
    session = Session(bind=connection, join_transaction_mode="create_savepoint")
    try:
        yield session
    finally:
        session.close()
        outer.rollback()
        connection.close()
