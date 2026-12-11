"""Event endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.clock import Clock, get_clock
from app.database import get_db
from app.schemas.event import EventCreate, EventPublic, EventUpdate
from app.security import get_current_user, require_admin
from app.services.events import EventService

router = APIRouter(tags=["events"])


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
