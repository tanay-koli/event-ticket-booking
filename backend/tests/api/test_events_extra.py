from __future__ import annotations

from datetime import datetime, timezone

from app.models import Event, User
from app.security import create_access_token

EVENTS = "/api/events"


def _admin(session_factory):
    session = session_factory()
    user = User(
        email="admin@example.com", name="A", password_hash="x", role="admin"
    )
    session.add(user)
    session.commit()
    user_id = user.id
    session.close()
    return {
        "Authorization": f"Bearer {create_access_token(subject=str(user_id), role='admin')}"
    }


def _create_event(session_factory, code="EVT-1"):
    session = session_factory()
    event = Event(
        code=code,
        name="Gig",
        venue="Hall",
        category="concert",
        starts_at=datetime(2026, 6, 1, 18, 0, tzinfo=timezone.utc),
        ticket_price=10000,
        total_seats=100,
        seats_available=100,
    )
    session.add(event)
    session.commit()
    event_id = event.id
    session.close()
    return event_id


def _payload(**overrides):
    data = {
        "code": "NEW-CODE",
        "name": "New",
        "venue": "Venue",
        "category": "concert",
        "starts_at": "2030-06-01T18:00:00Z",
        "ticket_price": 1000,
        "total_seats": 100,
    }
    data.update(overrides)
    return data


def test_create_rejects_available_above_total(client, session_factory):
    headers = _admin(session_factory)

    response = client.post(
        EVENTS,
        json=_payload(total_seats=100, seats_available=200),
        headers=headers,
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INVALID_SEATS"


def test_update_can_change_code_to_a_free_one(client, session_factory):
    headers = _admin(session_factory)
    event_id = _create_event(session_factory, code="OLD")

    response = client.put(
        f"{EVENTS}/{event_id}", json={"code": "BRAND-NEW"}, headers=headers
    )

    assert response.status_code == 200
    assert response.json()["code"] == "BRAND-NEW"


def test_update_changes_venue_category_and_start(client, session_factory):
    headers = _admin(session_factory)
    event_id = _create_event(session_factory)

    response = client.put(
        f"{EVENTS}/{event_id}",
        json={
            "venue": "New Venue",
            "category": "sports",
            "starts_at": "2031-01-01T00:00:00Z",
        },
        headers=headers,
    )

    assert response.status_code == 200
    body = response.json()
    assert body["venue"] == "New Venue"
    assert body["category"] == "sports"


def test_delete_missing_event_returns_404(client, session_factory):
    headers = _admin(session_factory)

    response = client.delete(f"{EVENTS}/9999", headers=headers)

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "EVENT_NOT_FOUND"
