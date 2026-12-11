from datetime import datetime, timezone

import pytest
from sqlalchemy.exc import IntegrityError

from app.models import Booking, Event, User


def _user(**overrides):
    data = {
        "email": "user@example.com",
        "name": "Test User",
        "password_hash": "hashed",
        "role": "user",
    }
    data.update(overrides)
    return User(**data)


def _event(**overrides):
    data = {
        "code": "EVT-1",
        "name": "Acoustic Night",
        "venue": "Grand Hall",
        "category": "concert",
        "starts_at": datetime(2026, 6, 1, 18, 0, tzinfo=timezone.utc),
        "ticket_price": 10000,
        "total_seats": 100,
        "seats_available": 100,
    }
    data.update(overrides)
    return Event(**data)


def test_user_email_must_be_unique(db_session):
    db_session.add(_user(email="duplicate@example.com"))
    db_session.commit()

    db_session.add(_user(email="duplicate@example.com"))
    with pytest.raises(IntegrityError):
        db_session.commit()


def test_event_code_must_be_unique(db_session):
    db_session.add(_event(code="CODE-1"))
    db_session.commit()

    db_session.add(_event(code="CODE-1"))
    with pytest.raises(IntegrityError):
        db_session.commit()


def test_event_seats_available_cannot_be_negative(db_session):
    db_session.add(_event(seats_available=-1))
    with pytest.raises(IntegrityError):
        db_session.commit()


def test_event_seats_available_cannot_exceed_total(db_session):
    db_session.add(_event(total_seats=10, seats_available=11))
    with pytest.raises(IntegrityError):
        db_session.commit()


def test_booking_status_must_be_confirmed_or_cancelled(db_session):
    user = _user()
    event = _event()
    db_session.add_all([user, event])
    db_session.commit()

    db_session.add(
        Booking(
            user_id=user.id,
            event_id=event.id,
            tickets=1,
            unit_price=10000,
            total_price=10000,
            status="maybe",
        )
    )
    with pytest.raises(IntegrityError):
        db_session.commit()
