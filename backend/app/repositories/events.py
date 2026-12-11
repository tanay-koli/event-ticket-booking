"""Event data access."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Booking, Event


class EventRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, event_id: int) -> Event | None:
        return self.db.get(Event, event_id)

    def get_by_code(self, code: str) -> Event | None:
        return self.db.scalar(select(Event).where(Event.code == code))

    def list_upcoming(self, now: datetime) -> list[Event]:
        stmt = (
            select(Event)
            .where(Event.starts_at > now)
            .order_by(Event.starts_at.asc(), Event.id.asc())
        )
        return list(self.db.scalars(stmt).all())

    def has_confirmed_bookings(self, event_id: int) -> bool:
        stmt = (
            select(func.count())
            .select_from(Booking)
            .where(
                Booking.event_id == event_id,
                Booking.status == "confirmed",
            )
        )
        return bool(self.db.scalar(stmt))

    def add(self, event: Event) -> Event:
        self.db.add(event)
        return event

    def delete(self, event: Event) -> None:
        self.db.delete(event)
