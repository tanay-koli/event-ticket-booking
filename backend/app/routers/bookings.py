"""Booking endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.clock import Clock, get_clock
from app.database import get_db
from app.models import User
from app.schemas.booking import BookingCreate, BookingPublic
from app.security import get_current_user
from app.services.bookings import BookingService

router = APIRouter(tags=["bookings"])


@router.post(
    "/api/events/{event_id}/book",
    response_model=BookingPublic,
    status_code=status.HTTP_201_CREATED,
)
def book_event(
    event_id: int,
    data: BookingCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    clock: Clock = Depends(get_clock),
) -> BookingPublic:
    return BookingService(db, clock).book(user, event_id, data)
