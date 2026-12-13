from __future__ import annotations

from sqlalchemy import select

from app.models import Booking, Event, EventTier, User
from scripts.seed_demo import seed_demo_data


def test_seed_demo_creates_users_events_tiers_and_is_idempotent(db_session):
    seed_demo_data(db_session)

    users = list(db_session.scalars(select(User)).all())
    events = list(db_session.scalars(select(Event)).all())
    tiers = list(db_session.scalars(select(EventTier)).all())
    bookings = list(db_session.scalars(select(Booking)).all())

    assert len(users) >= 3  # admin + demo users
    assert any(u.email == "demo@example.com" and u.role == "user" for u in users)
    assert len(events) >= 6
    assert all(e.image_url for e in events)
    assert len(tiers) >= len(events) * 3
    assert len(bookings) >= 2

    # Running again does not duplicate records
    seed_demo_data(db_session)
    assert len(list(db_session.scalars(select(User)).all())) == len(users)
    assert len(list(db_session.scalars(select(Event)).all())) == len(events)
    assert len(list(db_session.scalars(select(EventTier)).all())) == len(tiers)
    assert len(list(db_session.scalars(select(Booking)).all())) == len(bookings)
