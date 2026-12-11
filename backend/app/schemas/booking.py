"""Pydantic schemas for bookings."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.event import EventPublic


class BookingCreate(BaseModel):
    model_config = ConfigDict(extra="ignore")

    tickets: int = Field(strict=True, ge=1)


class BookingPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    event_id: int
    tickets: int
    unit_price: int
    total_price: int
    booked_at: datetime
    status: str
    cancelled_at: datetime | None = None


class BookingWithEvent(BookingPublic):
    event: EventPublic
