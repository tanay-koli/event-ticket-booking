"""Event business rules."""

from __future__ import annotations

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.clock import Clock
from app.errors import AppError
from app.models import Event, EventTier
from app.repositories.events import EventRepository
from app.schemas.event import (
    EventCreate,
    EventTierCreate,
    EventTierUpdate,
    EventUpdate,
)


def _validate_unique_tier_names(tiers: list[EventTierCreate] | list[EventTierUpdate]) -> None:
    seen: set[str] = set()
    for tier in tiers:
        normalized = tier.name.strip().lower()
        if not normalized:
            raise AppError("INVALID_TIER_NAME", "Tier name cannot be blank", 422)
        if normalized in seen:
            raise AppError(
                "DUPLICATE_TIER_NAME",
                f"Duplicate tier name: {tier.name.strip()}",
                422,
            )
        seen.add(normalized)


def _sync_event_totals_from_tiers(event: Event) -> None:
    if not event.tiers:
        return
    event.ticket_price = min(tier.price for tier in event.tiers)
    event.total_seats = sum(tier.total_seats for tier in event.tiers)
    event.seats_available = sum(tier.seats_available for tier in event.tiers)


def _build_tier(
    item: EventTierCreate | EventTierUpdate,
    index: int,
) -> EventTier:
    seats_available = (
        item.total_seats if item.seats_available is None else item.seats_available
    )
    if seats_available > item.total_seats:
        raise AppError(
            "INVALID_SEATS",
            "seats_available cannot exceed total_seats",
            422,
        )
    return EventTier(
        name=item.name.strip(),
        description=item.description.strip(),
        zone=item.zone,
        price=item.price,
        total_seats=item.total_seats,
        seats_available=seats_available,
        sort_order=index if item.sort_order is None else item.sort_order,
    )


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

        tiers_input = data.tiers or []
        if tiers_input:
            _validate_unique_tier_names(tiers_input)
            tier_models = [
                _build_tier(item, idx) for idx, item in enumerate(tiers_input)
            ]
            ticket_price = min(t.price for t in tier_models)
            total_seats = sum(t.total_seats for t in tier_models)
            seats_available = sum(t.seats_available for t in tier_models)
        else:
            tier_models = []
            ticket_price = data.ticket_price
            total_seats = data.total_seats
            seats_available = (
                data.total_seats if data.seats_available is None else data.seats_available
            )
            if seats_available > total_seats:
                raise AppError(
                    "INVALID_SEATS",
                    "seats_available cannot exceed total_seats",
                    422,
                )

        image_url = data.image_url.strip() if data.image_url else None
        event = Event(
            code=code,
            name=data.name.strip(),
            venue=data.venue.strip(),
            category=data.category,
            starts_at=data.starts_at,
            ticket_price=ticket_price,
            total_seats=total_seats,
            seats_available=seats_available,
            image_url=image_url or None,
            tiers=tier_models,
        )
        self.events.add(event)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise AppError(
                "EVENT_CODE_TAKEN", "An event with this code already exists", 409
            )
        return self.events.get_by_id(event.id) or event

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

    def _apply_tier_updates(self, event: Event, items: list[EventTierUpdate]) -> None:
        _validate_unique_tier_names(items)
        existing_by_id = {tier.id: tier for tier in event.tiers}
        kept_ids: set[int] = set()
        new_tiers: list[EventTier] = []

        for idx, item in enumerate(items):
            sort_order = idx if item.sort_order is None else item.sort_order
            if item.id is not None and item.id in existing_by_id:
                tier = existing_by_id[item.id]
                booked = tier.total_seats - tier.seats_available
                new_available = item.total_seats - booked
                if new_available < 0:
                    raise AppError(
                        "INVALID_SEATS",
                        f"Tier '{tier.name}' already has {booked} booked seats",
                        422,
                    )
                tier.name = item.name.strip()
                tier.description = item.description.strip()
                tier.zone = item.zone
                tier.price = item.price
                tier.total_seats = item.total_seats
                tier.seats_available = new_available
                tier.sort_order = sort_order
                kept_ids.add(tier.id)
                new_tiers.append(tier)
            else:
                new_tiers.append(_build_tier(item, sort_order))

        for existing in event.tiers:
            if existing.id not in kept_ids and existing.seats_available < existing.total_seats:
                raise AppError(
                    "TIER_HAS_BOOKINGS",
                    f"Cannot remove tier '{existing.name}' because it has active bookings",
                    409,
                )

        event.tiers = new_tiers
        _sync_event_totals_from_tiers(event)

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
        if "image_url" in data.model_fields_set:
            event.image_url = data.image_url.strip() if data.image_url else None
        if data.tiers is not None:
            self._apply_tier_updates(event, data.tiers)

        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise AppError(
                "EVENT_CODE_TAKEN", "An event with this code already exists", 409
            )
        return self.events.get_by_id(event.id) or event

    def add_seats(
        self, event_id: int, seats: int, tier_id: int | None = None
    ) -> Event:
        event = self.events.get_by_id(event_id)
        if event is None:
            raise AppError("EVENT_NOT_FOUND", "Event not found", 404)

        if tier_id is not None:
            tier = self.events.get_tier_by_id(event_id, tier_id)
            if tier is None:
                raise AppError("TIER_NOT_FOUND", "Ticket tier not found", 404)
            tier.total_seats += seats
            tier.seats_available += seats
        elif event.tiers:
            event.tiers[0].total_seats += seats
            event.tiers[0].seats_available += seats

        event.total_seats += seats
        event.seats_available += seats
        self.db.commit()
        return self.events.get_by_id(event.id) or event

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
