"""FastAPI application factory."""

from __future__ import annotations

from fastapi import FastAPI

from app.errors import register_exception_handlers
from app.routers import auth, bookings, events, health


def create_app() -> FastAPI:
    app = FastAPI(title="Event Ticket Booking System")
    register_exception_handlers(app)
    app.include_router(health.router)
    app.include_router(auth.router)
    app.include_router(events.router)
    app.include_router(bookings.router)
    return app


app = create_app()
