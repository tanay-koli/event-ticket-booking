"""Event ticket tier model."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:  # pragma: no cover
    from app.models.event import Event

ZONES = ("ga", "vip", "fanpit", "lounge", "seated")

_ZONE_CHECK = "zone IN ('ga', 'vip', 'fanpit', 'lounge', 'seated')"


class EventTier(Base):
    __tablename__ = "event_tiers"
    __table_args__ = (
        UniqueConstraint("event_id", "name", name="uq_event_tiers_event_name"),
        CheckConstraint(_ZONE_CHECK, name="ck_event_tiers_zone"),
        CheckConstraint("price >= 0", name="ck_event_tiers_price_non_negative"),
        CheckConstraint(
            "total_seats >= 0", name="ck_event_tiers_total_non_negative"
        ),
        CheckConstraint(
            "seats_available >= 0", name="ck_event_tiers_seats_non_negative"
        ),
        CheckConstraint(
            "seats_available <= total_seats", name="ck_event_tiers_seats_within_total"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    event_id: Mapped[int] = mapped_column(
        ForeignKey("events.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    zone: Mapped[str] = mapped_column(String(40), nullable=False, default="ga")
    price: Mapped[int] = mapped_column(Integer, nullable=False)
    total_seats: Mapped[int] = mapped_column(Integer, nullable=False)
    seats_available: Mapped[int] = mapped_column(Integer, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    event: Mapped["Event"] = relationship(back_populates="tiers")
