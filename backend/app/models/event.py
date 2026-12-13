"""Event model."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.clock import utcnow
from app.database import Base

if TYPE_CHECKING:  # pragma: no cover
    from app.models.booking import Booking
    from app.models.event_tier import EventTier

CATEGORIES = ("concert", "conference", "sports", "theatre")

_CATEGORY_CHECK = "category IN ('concert', 'conference', 'sports', 'theatre')"


class Event(Base):
    __tablename__ = "events"
    __table_args__ = (
        UniqueConstraint("code", name="uq_events_code"),
        CheckConstraint(_CATEGORY_CHECK, name="ck_events_category"),
        CheckConstraint("total_seats >= 0", name="ck_events_total_non_negative"),
        CheckConstraint(
            "seats_available >= 0", name="ck_events_seats_non_negative"
        ),
        CheckConstraint(
            "seats_available <= total_seats", name="ck_events_seats_within_total"
        ),
        CheckConstraint(
            "ticket_price >= 0", name="ck_events_price_non_negative"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(64), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    venue: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str] = mapped_column(String(20), nullable=False)
    starts_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    ticket_price: Mapped[int] = mapped_column(Integer, nullable=False)
    total_seats: Mapped[int] = mapped_column(Integer, nullable=False)
    seats_available: Mapped[int] = mapped_column(Integer, nullable=False)
    image_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utcnow
    )

    tiers: Mapped[list["EventTier"]] = relationship(
        back_populates="event",
        order_by="EventTier.sort_order, EventTier.price, EventTier.id",
        cascade="all, delete-orphan",
    )
    bookings: Mapped[list["Booking"]] = relationship(back_populates="event")
