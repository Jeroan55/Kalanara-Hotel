"""FastAPI application entry point.

File: backend/app/main.py

Every route lives under /api, matching the production setup where the
reverse proxy sends example.com/api/* to this service.
"""
import logging

from fastapi import FastAPI

from app.core.config import get_settings
from app.routers import health

settings = get_settings()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

app = FastAPI(
    title="Kalanara Reservation API",
    summary="Room availability and reservations for Kalanara City Hotel (portfolio demo).",
    version="0.1.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

app.include_router(health.router, prefix="/api")
