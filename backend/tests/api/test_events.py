from __future__ import annotations

from datetime import datetime, timezone

from app.models import Booking, Event, User
from app.security import create_access_token

EVENTS = "/api/events"


def _user(session_factory, email="user@example.com", role="user"):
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


def _event_payload(**overrides):
    data = {
        "code": "EVT-100",
        "name": "Acoustic Night",
        "venue": "Grand Hall",
        "category": "concert",
        "starts_at": "2030-06-01T18:00:00Z",
        "ticket_price": 50000,
        "total_seats": 120,
    }
    data.update(overrides)
    return data


def _create_event(session_factory, **overrides):
    data = {
        "code": "EVT-1",
        "name": "Gig",
        "venue": "Hall",
        "category": "concert",
        "starts_at": datetime(2026, 6, 1, 18, 0, tzinfo=timezone.utc),
        "ticket_price": 10000,
        "total_seats": 100,
        "seats_available": 100,
    }
    data.update(overrides)
    session = session_factory()
    event = Event(**data)
    session.add(event)
    session.commit()
    event_id = event.id
    session.close()
    return event_id


# --- create -----------------------------------------------------------------


def test_admin_can_create_event(client, session_factory):
    admin_id = _user(session_factory, email="admin@example.com", role="admin")

    response = client.post(
        EVENTS, json=_event_payload(), headers=_headers(admin_id, "admin")
    )

    assert response.status_code == 201
    body = response.json()
    assert body["code"] == "EVT-100"
    assert body["seats_available"] == 120


def test_normal_user_cannot_create_event(client, session_factory):
    user_id = _user(session_factory)

    response = client.post(
        EVENTS, json=_event_payload(), headers=_headers(user_id, "user")
    )

    assert response.status_code == 403


def test_create_event_requires_authentication(client):
    response = client.post(EVENTS, json=_event_payload())

    assert response.status_code == 401


def test_create_rejects_duplicate_code(client, session_factory):
    admin_id = _user(session_factory, role="admin")
    headers = _headers(admin_id, "admin")
    client.post(EVENTS, json=_event_payload(), headers=headers)

    response = client.post(EVENTS, json=_event_payload(name="Other"), headers=headers)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "EVENT_CODE_TAKEN"


def test_create_rejects_invalid_category(client, session_factory):
    admin_id = _user(session_factory, role="admin")

    response = client.post(
        EVENTS,
        json=_event_payload(category="banquet"),
        headers=_headers(admin_id, "admin"),
    )

    assert response.status_code == 422


# --- list -------------------------------------------------------------------


def test_list_requires_authentication(client):
    response = client.get(EVENTS)

    assert response.status_code == 401


def test_list_returns_only_upcoming_soonest_first(client, session_factory):
    user_id = _user(session_factory)
    _create_event(
        session_factory,
        code="PAST",
        starts_at=datetime(2025, 1, 1, tzinfo=timezone.utc),
    )
    _create_event(
        session_factory,
        code="LATER",
        starts_at=datetime(2026, 6, 1, tzinfo=timezone.utc),
    )
    _create_event(
        session_factory,
        code="SOON",
        starts_at=datetime(2026, 3, 1, tzinfo=timezone.utc),
    )

    response = client.get(EVENTS, headers=_headers(user_id, "user"))

    assert response.status_code == 200
    codes = [event["code"] for event in response.json()]
    assert codes == ["SOON", "LATER"]


# --- update -----------------------------------------------------------------


def test_admin_can_update_event_fields(client, session_factory):
    admin_id = _user(session_factory, role="admin")
    event_id = _create_event(session_factory)

    response = client.put(
        f"{EVENTS}/{event_id}",
        json={"name": "Renamed", "ticket_price": 20000},
        headers=_headers(admin_id, "admin"),
    )

    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Renamed"
    assert body["ticket_price"] == 20000


def test_update_never_changes_seats(client, session_factory):
    admin_id = _user(session_factory, role="admin")
    event_id = _create_event(session_factory, total_seats=100, seats_available=100)

    response = client.put(
        f"{EVENTS}/{event_id}",
        json={"seats_available": 0, "total_seats": 999},
        headers=_headers(admin_id, "admin"),
    )

    assert response.status_code == 200
    body = response.json()
    assert body["total_seats"] == 100
    assert body["seats_available"] == 100


def test_update_allows_keeping_own_code(client, session_factory):
    admin_id = _user(session_factory, role="admin")
    event_id = _create_event(session_factory, code="KEEP-1")

    response = client.put(
        f"{EVENTS}/{event_id}",
        json={"code": "KEEP-1", "name": "Same code"},
        headers=_headers(admin_id, "admin"),
    )

    assert response.status_code == 200


def test_update_rejects_duplicate_code(client, session_factory):
    admin_id = _user(session_factory, role="admin")
    _create_event(session_factory, code="TAKEN")
    other_id = _create_event(session_factory, code="FREE")

    response = client.put(
        f"{EVENTS}/{other_id}",
        json={"code": "TAKEN"},
        headers=_headers(admin_id, "admin"),
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "EVENT_CODE_TAKEN"


def test_update_missing_event_returns_404(client, session_factory):
    admin_id = _user(session_factory, role="admin")

    response = client.put(
        f"{EVENTS}/9999",
        json={"name": "Nope"},
        headers=_headers(admin_id, "admin"),
    )

    assert response.status_code == 404


# --- delete -----------------------------------------------------------------


def test_admin_can_delete_event_without_bookings(client, session_factory):
    admin_id = _user(session_factory, role="admin")
    event_id = _create_event(session_factory)

    response = client.delete(
        f"{EVENTS}/{event_id}", headers=_headers(admin_id, "admin")
    )

    assert response.status_code == 200


def test_delete_rejected_when_confirmed_bookings_exist(client, session_factory):
    admin_id = _user(session_factory, email="admin@example.com", role="admin")
    buyer_id = _user(session_factory, email="buyer@example.com", role="user")
    event_id = _create_event(session_factory)

    session = session_factory()
    session.add(
        Booking(
            user_id=buyer_id,
            event_id=event_id,
            tickets=1,
            unit_price=10000,
            total_price=10000,
            status="confirmed",
        )
    )
    session.commit()
    session.close()

    response = client.delete(
        f"{EVENTS}/{event_id}", headers=_headers(admin_id, "admin")
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "EVENT_HAS_BOOKINGS"


def test_delete_forbidden_for_normal_user(client, session_factory):
    user_id = _user(session_factory)
    event_id = _create_event(session_factory)

    response = client.delete(f"{EVENTS}/{event_id}", headers=_headers(user_id, "user"))

    assert response.status_code == 403
