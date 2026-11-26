"""FastAPI application entry point.

File: backend/app/main.py

Every route lives under /api, matching the production setup where the
reverse proxy sends example.com/api/* to this service.
"""
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.errors import register_error_handlers
from app.routers import admin, auth, availability, guests, health, reservations, rooms

settings = get_settings()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

app = FastAPI(
    title="Kalanara Reservation API",
    summary="Room availability and reservations for Kalanara City Hotel (portfolio demo).",
    version="0.3.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

# CORS: lets the static prototype (http://localhost:8080) call this API (port 8000)
# during development. Browsers block cross-origin calls unless the API allows them.
if not settings.is_production:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Content-Type"],
        allow_credentials=True,  # lets the staff dashboard send its session cookie
    )

register_error_handlers(app)

for router in (health.router, auth.router, rooms.router, availability.router,
               reservations.router, guests.router, admin.router):
    app.include_router(router, prefix="/api")
