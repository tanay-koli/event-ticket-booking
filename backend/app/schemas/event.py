"""Pydantic schemas for events and ticket tiers."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Category = Literal["concert", "conference", "sports", "theatre"]
TierZone = Literal["ga", "vip", "fanpit", "lounge", "seated"]


class EventTierCreate(BaseModel):
    model_config = ConfigDict(extra="ignore")

    name: str = Field(min_length=1, max_length=80)
    description: str = Field(default="", max_length=255)
    zone: TierZone = "ga"
    price: int = Field(ge=0)
    total_seats: int = Field(ge=0)
    seats_available: int | None = Field(default=None, ge=0)
    sort_order: int | None = None


class EventTierUpdate(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: int | None = None
    name: str = Field(min_length=1, max_length=80)
    description: str = Field(default="", max_length=255)
    zone: TierZone = "ga"
    price: int = Field(ge=0)
    total_seats: int = Field(ge=0)
    seats_available: int | None = Field(default=None, ge=0)
    sort_order: int | None = None


class EventTierPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_id: int
    name: str
    description: str
    zone: str
    price: int
    total_seats: int
    seats_available: int
    sort_order: int


class EventCreate(BaseModel):
    model_config = ConfigDict(extra="ignore")

    code: str = Field(min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=255)
    venue: str = Field(min_length=1, max_length=255)
    category: Category
    starts_at: datetime
    ticket_price: int = Field(default=0, ge=0)
    total_seats: int = Field(default=0, ge=0)
    seats_available: int | None = Field(default=None, ge=0)
    image_url: str | None = Field(default=None, max_length=512)
    tiers: list[EventTierCreate] | None = None


class EventUpdate(BaseModel):
    """Seat counts are intentionally absent unless managed through tiers."""

    model_config = ConfigDict(extra="ignore")

    code: str | None = Field(default=None, min_length=1, max_length=64)
    name: str | None = Field(default=None, min_length=1, max_length=255)
    venue: str | None = Field(default=None, min_length=1, max_length=255)
    category: Category | None = None
    starts_at: datetime | None = None
    ticket_price: int | None = Field(default=None, ge=0)
    image_url: str | None = Field(default=None, max_length=512)
    tiers: list[EventTierUpdate] | None = None


class AddSeatsRequest(BaseModel):
    model_config = ConfigDict(extra="ignore")

    seats: int = Field(strict=True, ge=1)
    tier_id: int | None = None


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
    image_url: str | None = None
    created_at: datetime
    tiers: list[EventTierPublic] = Field(default_factory=list)
