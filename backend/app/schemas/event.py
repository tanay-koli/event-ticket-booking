"""Pydantic schemas for events."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Category = Literal["concert", "conference", "sports", "theatre"]


class EventCreate(BaseModel):
    model_config = ConfigDict(extra="ignore")

    code: str = Field(min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=255)
    venue: str = Field(min_length=1, max_length=255)
    category: Category
    starts_at: datetime
    ticket_price: int = Field(ge=0)
    total_seats: int = Field(ge=0)
    seats_available: int | None = Field(default=None, ge=0)


class EventUpdate(BaseModel):
    """Seat counts are intentionally absent: seats change only via dedicated flows."""

    model_config = ConfigDict(extra="ignore")

    code: str | None = Field(default=None, min_length=1, max_length=64)
    name: str | None = Field(default=None, min_length=1, max_length=255)
    venue: str | None = Field(default=None, min_length=1, max_length=255)
    category: Category | None = None
    starts_at: datetime | None = None
    ticket_price: int | None = Field(default=None, ge=0)


class AddSeatsRequest(BaseModel):
    model_config = ConfigDict(extra="ignore")

    seats: int = Field(strict=True, ge=1)


class EventPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    ticket_price: int
    total_seats: int
    seats_available: int
    created_at: datetime
