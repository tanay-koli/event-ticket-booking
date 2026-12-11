from __future__ import annotations

from datetime import datetime, timezone

from app.models import Event, User
from app.security import create_access_token


def _user(session_factory, email="a@example.com", role="user"):
    session = session_factory()
    user = User(email=email, name="U", password_hash="x", role=role)
    session.add(user)
    session.commit()
    user_id = user.id
    session.close()
    return user_id


def _headers(user_id, role):
    token = create_access_token(subject=str(user_id), role=role)
    return {"Authorization": f"Bearer {token}"}


def _create_event(
    session_factory, code="EVT-1", total_seats=100, seats_available=100
):
    session = session_factory()
    event = Event(
        code=code,
        name="Gig",
        venue="Hall",
        category="concert",
        starts_at=datetime(2026, 6, 1, 18, 0, tzinfo=timezone.utc),
        ticket_price=10000,
        total_seats=total_seats,
        seats_available=seats_available,
    )
    session.add(event)
    session.commit()
    event_id = event.id
    session.close()
    return event_id


def test_admin_can_add_seats(client, session_factory):
    admin_id = _user(session_factory, role="admin")
    event_id = _create_event(session_factory, total_seats=100, seats_available=100)

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 50},
        headers=_headers(admin_id, "admin"),
    )

    assert response.status_code == 200
    body = response.json()
    assert body["total_seats"] == 150
    assert body["seats_available"] == 150


def test_add_seats_requires_authentication(client, session_factory):
    event_id = _create_event(session_factory)

    response = client.post(f"/api/events/{event_id}/add-seats", json={"seats": 10})

    assert response.status_code == 401


def test_add_seats_forbidden_for_normal_user(client, session_factory):
    user_id = _user(session_factory, role="user")
    event_id = _create_event(session_factory)

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 10},
        headers=_headers(user_id, "user"),
    )

    assert response.status_code == 403


def test_add_seats_rejects_zero(client, session_factory):
    admin_id = _user(session_factory, role="admin")
    event_id = _create_event(session_factory)

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 0},
        headers=_headers(admin_id, "admin"),
    )

    assert response.status_code == 422


def test_add_seats_rejects_negative(client, session_factory):
    admin_id = _user(session_factory, role="admin")
    event_id = _create_event(session_factory)

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": -5},
        headers=_headers(admin_id, "admin"),
    )

    assert response.status_code == 422


def test_add_seats_rejects_fraction(client, session_factory):
    admin_id = _user(session_factory, role="admin")
    event_id = _create_event(session_factory)

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 1.5},
        headers=_headers(admin_id, "admin"),
    )

    assert response.status_code == 422


def test_add_seats_rejects_string(client, session_factory):
    admin_id = _user(session_factory, role="admin")
    event_id = _create_event(session_factory)

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": "10"},
        headers=_headers(admin_id, "admin"),
    )

    assert response.status_code == 422


def test_add_seats_missing_event_returns_404(client, session_factory):
    admin_id = _user(session_factory, role="admin")

    response = client.post(
        "/api/events/9999/add-seats",
        json={"seats": 10},
        headers=_headers(admin_id, "admin"),
    )

    assert response.status_code == 404
