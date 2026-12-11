"""Event business rules."""

from __future__ import annotations

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.clock import Clock
from app.errors import AppError
from app.models import Event
from app.repositories.events import EventRepository
from app.schemas.event import EventCreate, EventUpdate


class EventService:
    def __init__(self, db: Session, clock: Clock) -> None:
        self.db = db
        self.clock = clock
        self.events = EventRepository(db)

    def create(self, data: EventCreate) -> Event:
        code = data.code.strip()
        if self.events.get_by_code(code) is not None:
            raise AppError(
                "EVENT_CODE_TAKEN", "An event with this code already exists", 409
            )

        seats_available = (
            data.total_seats if data.seats_available is None else data.seats_available
        )
        if seats_available > data.total_seats:
            raise AppError(
                "INVALID_SEATS",
                "seats_available cannot exceed total_seats",
                422,
            )

        event = Event(
            code=code,
            name=data.name.strip(),
            venue=data.venue.strip(),
            category=data.category,
            starts_at=data.starts_at,
            ticket_price=data.ticket_price,
            total_seats=data.total_seats,
            seats_available=seats_available,
        )
        self.events.add(event)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise AppError(
                "EVENT_CODE_TAKEN", "An event with this code already exists", 409
            )
        self.db.refresh(event)
        return event

    def list_upcoming(self) -> list[Event]:
        return self.events.list_upcoming(self.clock.now())

    def search(
        self,
        *,
        q: str | None = None,
        venue: str | None = None,
        category: str | None = None,
        date_from=None,
        date_to=None,
        min_price: int | None = None,
        max_price: int | None = None,
    ) -> list[Event]:
        return self.events.search(
            q=q,
            venue=venue,
            category=category,
            date_from=date_from,
            date_to=date_to,
            min_price=min_price,
            max_price=max_price,
        )

    def update(self, event_id: int, data: EventUpdate) -> Event:
        event = self.events.get_by_id(event_id)
        if event is None:
            raise AppError("EVENT_NOT_FOUND", "Event not found", 404)

        if data.code is not None and data.code.strip() != event.code:
            existing = self.events.get_by_code(data.code.strip())
            if existing is not None and existing.id != event.id:
                raise AppError(
                    "EVENT_CODE_TAKEN",
                    "An event with this code already exists",
                    409,
                )
            event.code = data.code.strip()

        if data.name is not None:
            event.name = data.name.strip()
        if data.venue is not None:
            event.venue = data.venue.strip()
        if data.category is not None:
            event.category = data.category
        if data.starts_at is not None:
            event.starts_at = data.starts_at
        if data.ticket_price is not None:
            event.ticket_price = data.ticket_price

        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise AppError(
                "EVENT_CODE_TAKEN", "An event with this code already exists", 409
            )
        self.db.refresh(event)
        return event

    def add_seats(self, event_id: int, seats: int) -> Event:
        event = self.events.get_by_id(event_id)
        if event is None:
            raise AppError("EVENT_NOT_FOUND", "Event not found", 404)
        event.total_seats += seats
        event.seats_available += seats
        self.db.commit()
        self.db.refresh(event)
        return event

    def delete(self, event_id: int) -> None:
        event = self.events.get_by_id(event_id)
        if event is None:
            raise AppError("EVENT_NOT_FOUND", "Event not found", 404)
        if self.events.has_confirmed_bookings(event_id):
            raise AppError(
                "EVENT_HAS_BOOKINGS",
                "Cannot delete an event that has confirmed bookings",
                409,
            )
        self.events.delete(event)
        self.db.commit()
