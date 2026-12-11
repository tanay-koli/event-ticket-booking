"""Booking business rules.

Seat decrement uses a single guarded UPDATE so concurrent bookings can never
oversell: the row is only touched when enough seats remain and the event has
not started. The booking insert happens in the same transaction.
"""

from __future__ import annotations

from sqlalchemy import update
from sqlalchemy.orm import Session

from app.clock import Clock
from app.errors import AppError
from app.models import Booking, Event, User
from app.repositories.bookings import BookingRepository
from app.repositories.events import EventRepository
from app.schemas.booking import BookingCreate


class BookingService:
    def __init__(self, db: Session, clock: Clock) -> None:
        self.db = db
        self.clock = clock
        self.bookings = BookingRepository(db)
        self.events = EventRepository(db)

    def book(self, user: User, event_id: int, data: BookingCreate) -> Booking:
        event = self.events.get_by_id(event_id)
        if event is None:
            raise AppError("EVENT_NOT_FOUND", "Event not found", 404)

        now = self.clock.now()
        unit_price = event.ticket_price

        result = self.db.execute(
            update(Event)
            .where(
                Event.id == event_id,
                Event.seats_available >= data.tickets,
                Event.starts_at > now,
            )
            .values(seats_available=Event.seats_available - data.tickets)
            .execution_options(synchronize_session=False)
        )
        if result.rowcount == 0:
            self.db.rollback()
            raise AppError(
                "EVENT_UNAVAILABLE",
                "Not enough seats available or the event has already started",
                409,
            )

        booking = Booking(
            user_id=user.id,
            event_id=event_id,
            tickets=data.tickets,
            unit_price=unit_price,
            total_price=unit_price * data.tickets,
            booked_at=now,
            status="confirmed",
        )
        self.bookings.add(booking)
        self.db.commit()
        self.db.refresh(booking)
        return booking
