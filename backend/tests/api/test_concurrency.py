from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.exc import OperationalError

from app.errors import AppError
from app.models import Booking, Event, User
from app.schemas.booking import BookingCreate
from app.services.bookings import BookingService

TOTAL_SEATS = 5
ATTEMPTS = 20


def _setup(session_factory):
    session = session_factory()
    try:
        user = User(
            email="racer@example.com", name="Racer", password_hash="x", role="user"
        )
        event = Event(
            code="RACE-1",
            name="Race",
            venue="Track",
            category="concert",
            starts_at=datetime(2026, 6, 1, 18, 0, tzinfo=timezone.utc),
            ticket_price=10000,
            total_seats=TOTAL_SEATS,
            seats_available=TOTAL_SEATS,
        )
        session.add_all([user, event])
        session.commit()
        return user.id, event.id
    finally:
        session.close()


def _attempt(user_id, event_id, session_factory, clock):
    for _ in range(30):
        session = session_factory()
        try:
            user = session.get(User, user_id)
            try:
                BookingService(session, clock).book(
                    user, event_id, BookingCreate(tickets=1)
                )
                return True
            except AppError:
                session.rollback()
                return False
        except OperationalError:
            session.rollback()
            time.sleep(0.01)
        finally:
            session.close()
    return False


def test_parallel_bookings_never_oversell(session_factory, clock):
    user_id, event_id = _setup(session_factory)

    with ThreadPoolExecutor(max_workers=12) as pool:
        results = list(
            pool.map(
                lambda _: _attempt(user_id, event_id, session_factory, clock),
                range(ATTEMPTS),
            )
        )

    session = session_factory()
    try:
        event = session.get(Event, event_id)
        confirmed = session.scalar(
            select(func.count())
            .select_from(Booking)
            .where(Booking.event_id == event_id, Booking.status == "confirmed")
        )
        seats = event.seats_available
    finally:
        session.close()

    assert seats >= 0
    assert confirmed <= TOTAL_SEATS
    assert confirmed == sum(results)
    assert seats + confirmed == TOTAL_SEATS
