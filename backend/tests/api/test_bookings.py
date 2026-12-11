from __future__ import annotations

from datetime import datetime, timezone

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
    total_seats=10,
    seats_available=10,
    ticket_price=10000,
):
    session = session_factory()
    event = Event(
        code=code,
        name=f"Event {code}",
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


def _insert_booking(
    session_factory, user_id, event_id, tickets=2, status="confirmed", unit_price=10000
):
    session = session_factory()
    booking = Booking(
        user_id=user_id,
        event_id=event_id,
        tickets=tickets,
        unit_price=unit_price,
        total_price=unit_price * tickets,
        status=status,
    )
    session.add(booking)
    session.commit()
    booking_id = booking.id
    session.close()
    return booking_id


def _seats_available(session_factory, event_id):
    session = session_factory()
    try:
        return session.get(Event, event_id).seats_available
    finally:
        session.close()


def _booking_status(session_factory, booking_id):
    session = session_factory()
    try:
        return session.get(Booking, booking_id).status
    finally:
        session.close()


def _book(client, event_id, user_id, tickets=2):
    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": tickets},
        headers=_headers(user_id),
    )
    assert response.status_code == 201
    return response.json()["id"]


# --- my bookings ------------------------------------------------------------


def test_my_bookings_requires_authentication(client):
    response = client.get("/api/bookings/me")

    assert response.status_code == 401


def test_my_bookings_returns_only_mine_newest_first_with_event(client, session_factory):
    me = _user(session_factory, "me@example.com")
    other = _user(session_factory, "other@example.com")
    event_a = _create_event(session_factory, code="AAA")
    event_b = _create_event(session_factory, code="BBB")

    first = _book(client, event_a, me, tickets=1)
    second = _book(client, event_b, me, tickets=1)
    _book(client, event_a, other, tickets=1)

    response = client.get("/api/bookings/me", headers=_headers(me))

    assert response.status_code == 200
    body = response.json()
    assert [item["id"] for item in body] == [second, first]
    assert body[0]["event"]["code"] == "BBB"


# --- cancel -----------------------------------------------------------------


def test_cancel_requires_authentication(client, session_factory):
    user_id = _user(session_factory, "u@example.com")
    event_id = _create_event(session_factory)
    booking_id = _book(client, event_id, user_id, tickets=1)

    response = client.post(f"/api/bookings/{booking_id}/cancel")

    assert response.status_code == 401


def test_cancel_restores_seats_and_marks_cancelled(client, session_factory):
    user_id = _user(session_factory, "u@example.com")
    event_id = _create_event(session_factory)
    booking_id = _book(client, event_id, user_id, tickets=2)
    assert _seats_available(session_factory, event_id) == 8

    response = client.post(
        f"/api/bookings/{booking_id}/cancel", headers=_headers(user_id)
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "cancelled"
    assert body["cancelled_at"] is not None
    assert _seats_available(session_factory, event_id) == 10


def test_cancel_forbidden_for_non_owner(client, session_factory):
    owner = _user(session_factory, "owner@example.com")
    intruder = _user(session_factory, "intruder@example.com")
    event_id = _create_event(session_factory)
    booking_id = _book(client, event_id, owner, tickets=2)

    response = client.post(
        f"/api/bookings/{booking_id}/cancel", headers=_headers(intruder)
    )

    assert response.status_code == 403
    assert _seats_available(session_factory, event_id) == 8
    assert _booking_status(session_factory, booking_id) == "confirmed"


def test_cancel_rejected_after_event_started(client, session_factory):
    user_id = _user(session_factory, "u@example.com")
    event_id = _create_event(
        session_factory,
        starts_at=datetime(2025, 1, 1, tzinfo=timezone.utc),
        total_seats=10,
        seats_available=8,
    )
    booking_id = _insert_booking(session_factory, user_id, event_id, tickets=2)

    response = client.post(
        f"/api/bookings/{booking_id}/cancel", headers=_headers(user_id)
    )

    assert response.status_code == 409
    assert _seats_available(session_factory, event_id) == 8
    assert _booking_status(session_factory, booking_id) == "confirmed"


def test_cancel_twice_rejected_and_seats_restored_once(client, session_factory):
    user_id = _user(session_factory, "u@example.com")
    event_id = _create_event(session_factory)
    booking_id = _book(client, event_id, user_id, tickets=2)

    first = client.post(
        f"/api/bookings/{booking_id}/cancel", headers=_headers(user_id)
    )
    second = client.post(
        f"/api/bookings/{booking_id}/cancel", headers=_headers(user_id)
    )

    assert first.status_code == 200
    assert second.status_code == 409
    assert _seats_available(session_factory, event_id) == 10


def test_cancel_missing_booking_returns_404(client, session_factory):
    user_id = _user(session_factory, "u@example.com")

    response = client.post(
        "/api/bookings/9999/cancel", headers=_headers(user_id)
    )

    assert response.status_code == 404
