from __future__ import annotations

from datetime import datetime, timezone

import pytest

from app.models import Booking, Event, User
from app.security import create_access_token


def _user(session_factory, email, role="user"):
    session = session_factory()
    user = User(email=email, name="U", password_hash="x", role=role)
    session.add(user)
    session.commit()
    user_id = user.id
    session.close()
    return user_id


def _headers(user_id, role="user"):
    token = create_access_token(subject=str(user_id), role=role)
    return {"Authorization": f"Bearer {token}"}


def _create_event(
    session_factory,
    code="EVT-1",
    *,
    starts_at=datetime(2026, 6, 1, 18, 0, tzinfo=timezone.utc),
    ticket_price=10000,
    total_seats=10,
    seats_available=10,
):
    session = session_factory()
    event = Event(
        code=code,
        name="Gig",
        venue="Hall",
        category="concert",
        starts_at=starts_at,
        ticket_price=ticket_price,
        total_seats=total_seats,
        seats_available=seats_available,
    )
    session.add(event)
    session.commit()
    event_id = event.id
    session.close()
    return event_id


def _seats_available(session_factory, event_id):
    session = session_factory()
    try:
        return session.get(Event, event_id).seats_available
    finally:
        session.close()


def _get_booking(session_factory, booking_id):
    session = session_factory()
    try:
        return session.get(Booking, booking_id)
    finally:
        session.close()


def test_booking_creates_record_and_decreases_seats(client, session_factory):
    user_id = _user(session_factory, "buyer@example.com")
    event_id = _create_event(session_factory, ticket_price=10000)

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2},
        headers=_headers(user_id),
    )

    assert response.status_code == 201
    body = response.json()
    assert body["tickets"] == 2
    assert body["unit_price"] == 10000
    assert body["total_price"] == 20000
    assert body["status"] == "confirmed"
    assert _seats_available(session_factory, event_id) == 8


def test_booking_requires_authentication(client, session_factory):
    event_id = _create_event(session_factory)

    response = client.post(f"/api/events/{event_id}/book", json={"tickets": 1})

    assert response.status_code == 401


@pytest.mark.parametrize("tickets", [0, -1, 1.5, "2", None])
def test_booking_rejects_invalid_ticket_counts(client, session_factory, tickets):
    user_id = _user(session_factory, "buyer@example.com")
    event_id = _create_event(session_factory)

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": tickets},
        headers=_headers(user_id),
    )

    assert response.status_code == 422
    assert _seats_available(session_factory, event_id) == 10


def test_booking_rejects_more_than_available(client, session_factory):
    user_id = _user(session_factory, "buyer@example.com")
    event_id = _create_event(session_factory, total_seats=3, seats_available=3)

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 5},
        headers=_headers(user_id),
    )

    assert response.status_code == 409
    assert _seats_available(session_factory, event_id) == 3


def test_booking_rejects_sold_out_event(client, session_factory):
    user_id = _user(session_factory, "buyer@example.com")
    event_id = _create_event(session_factory, total_seats=3, seats_available=0)

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 1},
        headers=_headers(user_id),
    )

    assert response.status_code == 409


def test_booking_rejects_event_that_has_started(client, session_factory):
    user_id = _user(session_factory, "buyer@example.com")
    event_id = _create_event(
        session_factory,
        starts_at=datetime(2025, 1, 1, tzinfo=timezone.utc),
    )

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 1},
        headers=_headers(user_id),
    )

    assert response.status_code == 409
    assert _seats_available(session_factory, event_id) == 10


def test_booking_missing_event_returns_404(client, session_factory):
    user_id = _user(session_factory, "buyer@example.com")

    response = client.post(
        "/api/events/9999/book",
        json={"tickets": 1},
        headers=_headers(user_id),
    )

    assert response.status_code == 404


def test_price_change_does_not_alter_existing_booking(client, session_factory):
    admin_id = _user(session_factory, "admin@example.com", role="admin")
    buyer_id = _user(session_factory, "buyer@example.com")
    event_id = _create_event(session_factory, ticket_price=10000)

    created = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2},
        headers=_headers(buyer_id),
    )
    assert created.status_code == 201
    booking_id = created.json()["id"]

    client.put(
        f"/api/events/{event_id}",
        json={"ticket_price": 50000},
        headers=_headers(admin_id, "admin"),
    )

    booking = _get_booking(session_factory, booking_id)
    assert booking.unit_price == 10000
    assert booking.total_price == 20000
