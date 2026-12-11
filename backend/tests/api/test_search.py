from __future__ import annotations

from datetime import datetime, timezone

from app.models import Event, User
from app.security import create_access_token

SEARCH = "/api/events/search"


def _user(session_factory, role="user"):
    session = session_factory()
    user = User(email="s@example.com", name="S", password_hash="x", role=role)
    session.add(user)
    session.commit()
    user_id = user.id
    session.close()
    return user_id


def _headers(user_id, role="user"):
    token = create_access_token(subject=str(user_id), role=role)
    return {"Authorization": f"Bearer {token}"}


def _mk(
    session_factory,
    code,
    *,
    name="Gig",
    venue="Hall",
    category="concert",
    starts_at=datetime(2026, 6, 1, 18, 0, tzinfo=timezone.utc),
    ticket_price=10000,
    total_seats=100,
    seats_available=100,
):
    session = session_factory()
    event = Event(
        code=code,
        name=name,
        venue=venue,
        category=category,
        starts_at=starts_at,
        ticket_price=ticket_price,
        total_seats=total_seats,
        seats_available=seats_available,
    )
    session.add(event)
    session.commit()
    session.close()


def _codes(response):
    return sorted(event["code"] for event in response.json())


def test_search_by_name_is_case_insensitive_partial(client, session_factory):
    user_id = _user(session_factory)
    _mk(session_factory, "JAZZ", name="Jazz Night")
    _mk(session_factory, "ROCK", name="Rock Show")

    response = client.get(
        SEARCH, params={"q": "jazz"}, headers=_headers(user_id)
    )

    assert response.status_code == 200
    assert _codes(response) == ["JAZZ"]


def test_search_by_venue(client, session_factory):
    user_id = _user(session_factory)
    _mk(session_factory, "HALL", venue="Grand Hall")
    _mk(session_factory, "FIELD", venue="Open Field")

    response = client.get(
        SEARCH, params={"venue": "Grand Hall"}, headers=_headers(user_id)
    )

    assert response.status_code == 200
    assert _codes(response) == ["HALL"]


def test_search_by_category(client, session_factory):
    user_id = _user(session_factory)
    _mk(session_factory, "CONC", category="concert")
    _mk(session_factory, "SPORT", category="sports")

    response = client.get(
        SEARCH, params={"category": "sports"}, headers=_headers(user_id)
    )

    assert response.status_code == 200
    assert _codes(response) == ["SPORT"]


def test_search_by_date_range(client, session_factory):
    user_id = _user(session_factory)
    _mk(session_factory, "MAR", starts_at=datetime(2026, 3, 1, tzinfo=timezone.utc))
    _mk(session_factory, "JUN", starts_at=datetime(2026, 6, 1, tzinfo=timezone.utc))
    _mk(session_factory, "SEP", starts_at=datetime(2026, 9, 1, tzinfo=timezone.utc))

    response = client.get(
        SEARCH,
        params={
            "date_from": "2026-05-01T00:00:00Z",
            "date_to": "2026-08-01T00:00:00Z",
        },
        headers=_headers(user_id),
    )

    assert response.status_code == 200
    assert _codes(response) == ["JUN"]


def test_search_by_price_range(client, session_factory):
    user_id = _user(session_factory)
    _mk(session_factory, "CHEAP", ticket_price=100)
    _mk(session_factory, "MID", ticket_price=500)
    _mk(session_factory, "PRICEY", ticket_price=1000)

    response = client.get(
        SEARCH,
        params={"min_price": 200, "max_price": 800},
        headers=_headers(user_id),
    )

    assert response.status_code == 200
    assert _codes(response) == ["MID"]


def test_search_combines_filters(client, session_factory):
    user_id = _user(session_factory)
    _mk(
        session_factory,
        "MATCH",
        category="theatre",
        venue="Grand Hall",
        ticket_price=5000,
    )
    _mk(
        session_factory,
        "WRONG_VENUE",
        category="theatre",
        venue="Open Field",
        ticket_price=5000,
    )
    _mk(
        session_factory,
        "WRONG_PRICE",
        category="theatre",
        venue="Grand Hall",
        ticket_price=9000,
    )

    response = client.get(
        SEARCH,
        params={"category": "theatre", "venue": "Grand Hall", "max_price": 6000},
        headers=_headers(user_id),
    )

    assert response.status_code == 200
    assert _codes(response) == ["MATCH"]


def test_search_empty_results(client, session_factory):
    user_id = _user(session_factory)
    _mk(session_factory, "JAZZ", name="Jazz Night")

    response = client.get(
        SEARCH, params={"q": "nothing-matches"}, headers=_headers(user_id)
    )

    assert response.status_code == 200
    assert response.json() == []


def test_search_rejects_inverted_price_range(client, session_factory):
    user_id = _user(session_factory)

    response = client.get(
        SEARCH,
        params={"min_price": 1000, "max_price": 100},
        headers=_headers(user_id),
    )

    assert response.status_code == 422


def test_search_rejects_inverted_date_range(client, session_factory):
    user_id = _user(session_factory)

    response = client.get(
        SEARCH,
        params={
            "date_from": "2026-09-01T00:00:00Z",
            "date_to": "2026-01-01T00:00:00Z",
        },
        headers=_headers(user_id),
    )

    assert response.status_code == 422


def test_search_rejects_invalid_category(client, session_factory):
    user_id = _user(session_factory)

    response = client.get(
        SEARCH, params={"category": "banquet"}, headers=_headers(user_id)
    )

    assert response.status_code == 422


def test_search_requires_authentication(client):
    response = client.get(SEARCH, params={"q": "x"})

    assert response.status_code == 401
