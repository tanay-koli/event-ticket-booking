"""Booking business rules.

Seat decrement uses a single guarded UPDATE so concurrent bookings can never
oversell: the row is only touched when enough seats remain and the event has
not started. The booking insert happens in the same transaction.
"""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import update
from sqlalchemy.orm import Session

from app.clock import Clock
from app.errors import AppError
from app.models import Booking, Event, User
from app.repositories.bookings import BookingRepository
from app.repositories.events import EventRepository
from app.schemas.booking import BookingCreate


def _has_started(starts_at: datetime, now: datetime) -> bool:
    if starts_at.tzinfo is None:
        starts_at = starts_at.replace(tzinfo=timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    return starts_at <= now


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

    def list_mine(self, user: User) -> list[Booking]:
        return self.bookings.list_by_user(user.id)

    def cancel(self, user: User, booking_id: int) -> Booking:
        booking = self.bookings.get_by_id(booking_id)
        if booking is None:
            raise AppError("BOOKING_NOT_FOUND", "Booking not found", 404)
        if booking.user_id != user.id:
            raise AppError(
                "FORBIDDEN", "You can only cancel your own bookings", 403
            )
        if booking.status == "cancelled":
            raise AppError(
                "BOOKING_ALREADY_CANCELLED", "Booking is already cancelled", 409
            )

        event = self.events.get_by_id(booking.event_id)
        if event is None:
            raise AppError("EVENT_NOT_FOUND", "Event not found", 404)

        now = self.clock.now()
        if _has_started(event.starts_at, now):
            raise AppError(
                "EVENT_STARTED",
                "A booking cannot be cancelled after the event has started",
                409,
            )

        result = self.db.execute(
            update(Booking)
            .where(Booking.id == booking_id, Booking.status == "confirmed")
            .values(status="cancelled", cancelled_at=now)
            .execution_options(synchronize_session=False)
        )
        if result.rowcount == 0:
            self.db.rollback()
            raise AppError(
                "BOOKING_ALREADY_CANCELLED", "Booking is already cancelled", 409
            )

        restored = self.db.execute(
            update(Event)
            .where(
                Event.id == booking.event_id,
                Event.seats_available + booking.tickets <= Event.total_seats,
            )
            .values(seats_available=Event.seats_available + booking.tickets)
            .execution_options(synchronize_session=False)
        )
        if restored.rowcount == 0:
            self.db.rollback()
            raise AppError("SEAT_RESTORE_FAILED", "Could not restore seats", 409)

        self.db.commit()
        self.db.refresh(booking)
        return booking
