"""Event data access."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models import Booking, Event, EventTier


class EventRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, event_id: int) -> Event | None:
        stmt = (
            select(Event)
            .options(selectinload(Event.tiers))
            .where(Event.id == event_id)
        )
        return self.db.scalar(stmt)

    def get_by_code(self, code: str) -> Event | None:
        return self.db.scalar(select(Event).where(Event.code == code))

    def get_tier_by_id(self, event_id: int, tier_id: int) -> EventTier | None:
        stmt = select(EventTier).where(
            EventTier.id == tier_id, EventTier.event_id == event_id
        )
        return self.db.scalar(stmt)

    def get_default_tier(self, event_id: int) -> EventTier | None:
        available = self.db.scalar(
            select(EventTier)
            .where(EventTier.event_id == event_id, EventTier.seats_available > 0)
            .order_by(EventTier.price.asc(), EventTier.sort_order.asc(), EventTier.id.asc())
        )
        if available is not None:
            return available
        return self.db.scalar(
            select(EventTier)
            .where(EventTier.event_id == event_id)
            .order_by(EventTier.sort_order.asc(), EventTier.price.asc(), EventTier.id.asc())
        )

    def list_upcoming(self, now: datetime) -> list[Event]:
        stmt = (
            select(Event)
            .options(selectinload(Event.tiers))
            .where(Event.starts_at > now)
            .order_by(Event.starts_at.asc(), Event.id.asc())
        )
        return list(self.db.scalars(stmt).all())

    def search(
        self,
        *,
        q: str | None = None,
        venue: str | None = None,
        category: str | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        min_price: int | None = None,
        max_price: int | None = None,
    ) -> list[Event]:
        stmt = select(Event).options(selectinload(Event.tiers))
        if q:
            stmt = stmt.where(Event.name.ilike(f"%{q}%"))
        if venue:
            stmt = stmt.where(Event.venue.ilike(f"%{venue}%"))
        if category is not None:
            stmt = stmt.where(Event.category == category)
        if date_from is not None:
            stmt = stmt.where(Event.starts_at >= date_from)
        if date_to is not None:
            stmt = stmt.where(Event.starts_at <= date_to)
        if min_price is not None:
            stmt = stmt.where(Event.ticket_price >= min_price)
        if max_price is not None:
            stmt = stmt.where(Event.ticket_price <= max_price)
        stmt = stmt.order_by(Event.starts_at.asc(), Event.id.asc())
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
