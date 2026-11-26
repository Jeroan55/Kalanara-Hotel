"""Tests for the health endpoint.

File: backend/tests/test_health.py
Run inside the container:  docker compose exec api pytest
"""
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.database.session import get_db
from app.main import app

client = TestClient(app)


def test_health_ok_when_database_reachable():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_health_returns_503_without_leaking_details_when_database_down():
    class BrokenSession:
        def execute(self, *args, **kwargs):
            raise OperationalError("SELECT 1", {}, Exception("connection refused: secret-host:5432"))

    # dependency_overrides swaps a real dependency for a fake one, only in this test
    app.dependency_overrides[get_db] = lambda: BrokenSession()
    try:
        response = client.get("/api/health")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 503
    assert response.json() == {"status": "degraded", "database": "unavailable"}
    assert "secret-host" not in response.text


def test_swagger_docs_available():
    assert client.get("/api/docs").status_code == 200
    assert client.get("/api/openapi.json").json()["info"]["title"] == "Kalanara Reservation API"
