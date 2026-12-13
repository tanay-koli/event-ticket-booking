"""Booking business rules.

Seat decrement uses guarded UPDATE statements so concurrent bookings can never
oversell: both the selected tier (if any) and the event row are updated atomically
in the same transaction before inserting the booking record.
"""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import update
from sqlalchemy.orm import Session

from app.clock import Clock
from app.errors import AppError
from app.models import Booking, Event, EventTier, User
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

    def _resolve_tier(self, event: Event, tier_id: int | None) -> EventTier | None:
        if tier_id is not None:
            tier = self.events.get_tier_by_id(event.id, tier_id)
            if tier is None:
                raise AppError("TIER_NOT_FOUND", "Ticket tier not found", 404)
            return tier
        if event.tiers:
            return self.events.get_default_tier(event.id)
        return None

    def book(self, user: User, event_id: int, data: BookingCreate) -> Booking:
        event = self.events.get_by_id(event_id)
        if event is None:
            raise AppError("EVENT_NOT_FOUND", "Event not found", 404)

        tier = self._resolve_tier(event, data.tier_id)
        now = self.clock.now()
        unit_price = tier.price if tier is not None else event.ticket_price

        if tier is not None:
            tier_res = self.db.execute(
                update(EventTier)
                .where(
                    EventTier.id == tier.id,
                    EventTier.event_id == event_id,
                    EventTier.seats_available >= data.tickets,
                )
                .values(seats_available=EventTier.seats_available - data.tickets)
                .execution_options(synchronize_session=False)
            )
            if tier_res.rowcount == 0:
                self.db.rollback()
                raise AppError(
                    "EVENT_UNAVAILABLE",
                    "Not enough seats available in this tier",
                    409,
                )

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
            tier_id=tier.id if tier is not None else None,
            tier_name=tier.name if tier is not None else None,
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

        if booking.tier_id is not None:
            tier_restored = self.db.execute(
                update(EventTier)
                .where(
                    EventTier.id == booking.tier_id,
                    EventTier.seats_available + booking.tickets
                    <= EventTier.total_seats,
                )
                .values(seats_available=EventTier.seats_available + booking.tickets)
                .execution_options(synchronize_session=False)
            )
            if tier_restored.rowcount == 0:
                self.db.rollback()
                raise AppError(
                    "SEAT_RESTORE_FAILED", "Could not restore tier seats", 409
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
