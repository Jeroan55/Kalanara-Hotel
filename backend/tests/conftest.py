"""Shared test fixtures.

File: backend/tests/conftest.py

The `db` fixture gives each test a session inside a transaction that is
ROLLED BACK afterwards, so tests can insert anything without leaving data
behind in your development database. Requires the migrations to have been
applied (`alembic upgrade head`).
"""
from collections.abc import Iterator
from decimal import Decimal
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.database.session import engine, get_db
from app.main import app
from app.core.security import hash_password
from app.models import Amenity, Room, RoomStatus, RoomType, User, UserRole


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


@pytest.fixture
def client(db: Session) -> Iterator[TestClient]:
    """An HTTP test client whose requests use the rolled-back `db` session,
    so API tests never leave data behind either."""
    app.dependency_overrides[get_db] = lambda: db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
def small_hotel(db: Session) -> RoomType:
    """A private test room type with 2 sellable rooms and 1 under maintenance.
    Independent of the seeded demo data, so results are predictable."""
    tag = uuid4().hex[:6]
    room_type = RoomType(
        slug=f"test-loft-{tag}", name=f"Test Loft {tag}", description="For tests",
        capacity=2, bed_configuration="1 king bed",
        room_size_sqm=Decimal("30"), base_price=Decimal("1000000"),
    )
    room_type.amenities = [Amenity(name=f"Test amenity {tag}")]
    room_type.rooms = [
        Room(room_number=f"A{tag[:4]}", floor=1, status=RoomStatus.AVAILABLE),
        Room(room_number=f"B{tag[:4]}", floor=1, status=RoomStatus.AVAILABLE),
        Room(room_number=f"M{tag[:4]}", floor=1, status=RoomStatus.MAINTENANCE),
    ]
    db.add(room_type)
    db.flush()
    return room_type


TEST_PASSWORD = "correct-horse-battery-staple"


@pytest.fixture
def users(db: Session) -> dict[str, User]:
    """One admin and one staff account, created inside the rolled-back test transaction."""
    tag = uuid4().hex[:6]
    accounts = {
        role.value: User(username=f"{role.value}-{tag}", email=f"{role.value}-{tag}@example.com",
                         role=role, hashed_password=hash_password(TEST_PASSWORD))
        for role in (UserRole.ADMIN, UserRole.STAFF)
    }
    db.add_all(accounts.values())
    db.flush()
    return accounts


def login_as(client: TestClient, user: User, password: str = TEST_PASSWORD):
    """Log the test client in; the session cookie is kept for later requests."""
    return client.post("/api/auth/login", json={"username": user.username, "password": password})


@pytest.fixture(autouse=True)
def fresh_rate_limits():
    """Every test starts with empty rate-limit counters."""
    from app.core.rate_limit import limiter
    limiter.reset()
    yield
    limiter.reset()
