from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

from app.models import Event, User
from app.security import create_access_token


def _user(session_factory, email, role="user"):
    session = session_factory()
    user = User(email=email, name="Tester", password_hash="x", role=role)
    session.add(user)
    session.commit()
    user_id = user.id
    session.close()
    return user_id


def _headers(user_id, role="user"):
    token = create_access_token(subject=str(user_id), role=role)
    return {"Authorization": f"Bearer {token}"}


def _sample_tiers():
    return [
        {
            "name": "GA",
            "description": "Back of venue · Standing",
            "zone": "ga",
            "price": 200000,
            "total_seats": 50,
        },
        {
            "name": "VIP",
            "description": "Elevated deck · Express entry",
            "zone": "vip",
            "price": 350000,
            "total_seats": 20,
        },
        {
            "name": "Fanpit",
            "description": "Front of stage · Standing",
            "zone": "fanpit",
            "price": 500000,
            "total_seats": 5,
        },
    ]


def test_create_event_with_tiers_and_image(client, session_factory):
    admin_id = _user(session_factory, "admin@example.com", role="admin")

    response = client.post(
        "/api/events",
        json={
            "code": "SUNBURN-26",
            "name": "Sunburn Arena ft. DJ Snake",
            "venue": "Terraform Arena, Bengaluru",
            "category": "concert",
            "starts_at": "2026-08-15T14:30:00Z",
            "ticket_price": 0,
            "total_seats": 0,
            "image_url": "/images/events/concert-1.svg",
            "tiers": _sample_tiers(),
        },
        headers=_headers(admin_id, role="admin"),
    )

    assert response.status_code == 201
    body = response.json()
    assert body["image_url"] == "/images/events/concert-1.svg"
    assert body["ticket_price"] == 200000
    assert body["total_seats"] == 75
    assert body["seats_available"] == 75
    assert [t["name"] for t in body["tiers"]] == ["GA", "VIP", "Fanpit"]
    assert [t["seats_available"] for t in body["tiers"]] == [50, 20, 5]


def test_create_event_rejects_duplicate_tier_names(client, session_factory):
    admin_id = _user(session_factory, "admin@example.com", role="admin")

    response = client.post(
        "/api/events",
        json={
            "code": "DUP-TIER",
            "name": "Dup Tier Show",
            "venue": "Arena",
            "category": "concert",
            "starts_at": "2026-08-15T14:30:00Z",
            "ticket_price": 100000,
            "total_seats": 10,
            "tiers": [
                {"name": "VIP", "zone": "vip", "price": 100000, "total_seats": 5},
                {"name": "vip", "zone": "vip", "price": 200000, "total_seats": 5},
            ],
        },
        headers=_headers(admin_id, role="admin"),
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "DUPLICATE_TIER_NAME"


def test_book_specific_tier_and_cancel_restores_tier_seats(client, session_factory):
    admin_id = _user(session_factory, "admin@example.com", role="admin")
    buyer_id = _user(session_factory, "buyer@example.com")

    created = client.post(
        "/api/events",
        json={
            "code": "TIER-BOOK",
            "name": "Martin Garrix Live",
            "venue": "Narendra Modi Stadium, Ahmedabad",
            "category": "concert",
            "starts_at": "2026-09-10T15:00:00Z",
            "ticket_price": 0,
            "total_seats": 0,
            "tiers": _sample_tiers(),
        },
        headers=_headers(admin_id, role="admin"),
    ).json()

    vip_tier = next(t for t in created["tiers"] if t["name"] == "VIP")
    fanpit_tier = next(t for t in created["tiers"] if t["name"] == "Fanpit")

    # Booking more than Fanpit's 5 seats fails even though total seats = 75
    fail = client.post(
        f"/api/events/{created['id']}/book",
        json={"tickets": 6, "tier_id": fanpit_tier["id"]},
        headers=_headers(buyer_id),
    )
    assert fail.status_code == 409

    # Booking 2 VIP tickets uses VIP price (350000) and decrements VIP + event seats
    booked = client.post(
        f"/api/events/{created['id']}/book",
        json={"tickets": 2, "tier_id": vip_tier["id"]},
        headers=_headers(buyer_id),
    )
    assert booked.status_code == 201
    booking = booked.json()
    assert booking["tier_id"] == vip_tier["id"]
    assert booking["tier_name"] == "VIP"
    assert booking["unit_price"] == 350000
    assert booking["total_price"] == 700000

    events_after_book = client.get("/api/events", headers=_headers(buyer_id)).json()
    event_after_book = next(e for e in events_after_book if e["id"] == created["id"])
    assert event_after_book["seats_available"] == 73
    vip_after = next(t for t in event_after_book["tiers"] if t["id"] == vip_tier["id"])
    assert vip_after["seats_available"] == 18

    # Cancelling restores both VIP tier seats and event total available seats
    cancelled = client.post(
        f"/api/bookings/{booking['id']}/cancel",
        headers=_headers(buyer_id),
    )
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "cancelled"

    events_after_cancel = client.get("/api/events", headers=_headers(buyer_id)).json()
    event_after_cancel = next(e for e in events_after_cancel if e["id"] == created["id"])
    assert event_after_cancel["seats_available"] == 75
    vip_restored = next(t for t in event_after_cancel["tiers"] if t["id"] == vip_tier["id"])
    assert vip_restored["seats_available"] == 20


def test_admin_add_seats_to_specific_tier(client, session_factory):
    admin_id = _user(session_factory, "admin@example.com", role="admin")
    created = client.post(
        "/api/events",
        json={
            "code": "ADD-TIER",
            "name": "Tech Summit",
            "venue": "Jio World Convention Centre, Mumbai",
            "category": "conference",
            "starts_at": "2026-10-05T09:00:00Z",
            "ticket_price": 0,
            "total_seats": 0,
            "tiers": _sample_tiers(),
        },
        headers=_headers(admin_id, role="admin"),
    ).json()

    fanpit = next(t for t in created["tiers"] if t["name"] == "Fanpit")
    res = client.post(
        f"/api/events/{created['id']}/add-seats",
        json={"seats": 15, "tier_id": fanpit["id"]},
        headers=_headers(admin_id, role="admin"),
    )
    assert res.status_code == 200
    updated = res.json()
    assert updated["total_seats"] == 90
    assert updated["seats_available"] == 90
    updated_fanpit = next(t for t in updated["tiers"] if t["id"] == fanpit["id"])
    assert updated_fanpit["total_seats"] == 20
    assert updated_fanpit["seats_available"] == 20


def test_update_event_tiers_and_image(client, session_factory):
    admin_id = _user(session_factory, "admin@example.com", role="admin")
    created = client.post(
        "/api/events",
        json={
            "code": "UPD-TIER",
            "name": "Comedy Gala",
            "venue": "NCPA, Mumbai",
            "category": "theatre",
            "starts_at": "2026-11-12T18:00:00Z",
            "ticket_price": 0,
            "total_seats": 0,
            "tiers": [
                {"name": "Silver", "zone": "ga", "price": 99900, "total_seats": 30},
                {"name": "Gold", "zone": "vip", "price": 199900, "total_seats": 10},
            ],
        },
        headers=_headers(admin_id, role="admin"),
    ).json()

    silver = next(t for t in created["tiers"] if t["name"] == "Silver")
    res = client.put(
        f"/api/events/{created['id']}",
        json={
            "image_url": "/images/events/theatre-1.svg",
            "tiers": [
                {
                    "id": silver["id"],
                    "name": "Silver",
                    "description": "Main floor seating",
                    "zone": "ga",
                    "price": 129900,
                    "total_seats": 40,
                },
                {
                    "name": "Platinum",
                    "description": "Front row",
                    "zone": "fanpit",
                    "price": 299900,
                    "total_seats": 8,
                },
            ],
        },
        headers=_headers(admin_id, role="admin"),
    )
    assert res.status_code == 200
    body = res.json()
    assert body["image_url"] == "/images/events/theatre-1.svg"
    assert body["ticket_price"] == 129900
    assert body["total_seats"] == 48
    assert body["seats_available"] == 48
    assert [t["name"] for t in body["tiers"]] == ["Silver", "Platinum"]


def test_concurrent_tier_bookings_never_oversell(client, session_factory):
    admin_id = _user(session_factory, "admin@example.com", role="admin")
    buyers = [_user(session_factory, f"b{i}@example.com") for i in range(8)]

    created = client.post(
        "/api/events",
        json={
            "code": "RACE-TIER",
            "name": "Limited Pit Show",
            "venue": "Club",
            "category": "concert",
            "starts_at": "2026-12-01T19:00:00Z",
            "ticket_price": 0,
            "total_seats": 0,
            "tiers": [
                {"name": "GA", "zone": "ga", "price": 100000, "total_seats": 50},
                {"name": "Fanpit", "zone": "fanpit", "price": 400000, "total_seats": 3},
            ],
        },
        headers=_headers(admin_id, role="admin"),
    ).json()

    fanpit = next(t for t in created["tiers"] if t["name"] == "Fanpit")

    def attempt(uid: int) -> int:
        r = client.post(
            f"/api/events/{created['id']}/book",
            json={"tickets": 1, "tier_id": fanpit["id"]},
            headers=_headers(uid),
        )
        return r.status_code

    with ThreadPoolExecutor(max_workers=8) as pool:
        statuses = list(pool.map(attempt, buyers))

    assert statuses.count(201) == 3
    assert statuses.count(409) == 5

    events = client.get("/api/events", headers=_headers(buyers[0])).json()
    ev = next(e for e in events if e["id"] == created["id"])
    assert ev["seats_available"] == 50
    fp = next(t for t in ev["tiers"] if t["id"] == fanpit["id"])
    assert fp["seats_available"] == 0
