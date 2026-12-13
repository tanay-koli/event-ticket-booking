"""Event endpoints."""

from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.clock import Clock, get_clock
from app.database import get_db
from app.errors import AppError
from app.schemas.event import (
    AddSeatsRequest,
    Category,
    EventCreate,
    EventPublic,
    EventUpdate,
)
from app.security import get_current_user, require_admin
from app.services.events import EventService

router = APIRouter(tags=["events"])


def _as_utc(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


@router.post(
    "/api/events",
    response_model=EventPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_event(
    data: EventCreate,
    db: Session = Depends(get_db),
    admin=Depends(require_admin),
    clock: Clock = Depends(get_clock),
) -> EventPublic:
    return EventService(db, clock).create(data)


@router.get("/api/events", response_model=list[EventPublic])
def list_events(
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
    clock: Clock = Depends(get_clock),
) -> list[EventPublic]:
    return EventService(db, clock).list_upcoming()


@router.get("/api/events/search", response_model=list[EventPublic])
def search_events(
    q: str | None = None,
    venue: str | None = None,
    category: Category | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    min_price: int | None = Query(default=None, ge=0),
    max_price: int | None = Query(default=None, ge=0),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
    clock: Clock = Depends(get_clock),
) -> list[EventPublic]:
    if min_price is not None and max_price is not None and min_price > max_price:
        raise AppError("INVALID_PRICE_RANGE", "min_price cannot exceed max_price", 422)
    start = _as_utc(date_from)
    end = _as_utc(date_to)
    if start is not None and end is not None and start > end:
        raise AppError("INVALID_DATE_RANGE", "date_from cannot be after date_to", 422)
    return EventService(db, clock).search(
        q=q,
        venue=venue,
        category=category,
        date_from=start,
        date_to=end,
        min_price=min_price,
        max_price=max_price,
    )


@router.post(
    "/api/events/{event_id}/add-seats",
    response_model=EventPublic,
)
def add_seats(
    event_id: int,
    data: AddSeatsRequest,
    db: Session = Depends(get_db),
    admin=Depends(require_admin),
    clock: Clock = Depends(get_clock),
) -> EventPublic:
    return EventService(db, clock).add_seats(event_id, data.seats, data.tier_id)


@router.put("/api/events/{event_id}", response_model=EventPublic)
def update_event(
    event_id: int,
    data: EventUpdate,
    db: Session = Depends(get_db),
    admin=Depends(require_admin),
    clock: Clock = Depends(get_clock),
) -> EventPublic:
    return EventService(db, clock).update(event_id, data)


@router.delete("/api/events/{event_id}")
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    admin=Depends(require_admin),
    clock: Clock = Depends(get_clock),
) -> dict[str, str]:
    EventService(db, clock).delete(event_id)
    return {"status": "deleted"}
