"""Seed rich placeholder users, events, ticket tiers, and sample bookings.

Run from the backend directory:  python -m scripts.seed_demo
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import SessionLocal
from app.models import Booking, Event, EventTier, User
from app.security import hash_password
from scripts.seed_admin import ensure_admin


def _ensure_user(db: Session, *, email: str, name: str, password: str) -> User:
    normalized = email.strip().lower()
    existing = db.scalar(select(User).where(User.email == normalized))
    if existing is not None:
        return existing
    user = User(
        email=normalized,
        name=name,
        password_hash=hash_password(password),
        role="user",
    )
    db.add(user)
    db.flush()
    return user


def _demo_catalog(now: datetime) -> list[dict]:
    return [
        {
            "code": "SUNBURN-BLR-26",
            "name": "Sunburn Arena ft. DJ Snake",
            "venue": "Terraform Arena, Bengaluru",
            "category": "concert",
            "starts_at": now + timedelta(days=14),
            "image_url": "/images/events/concert-edm.jpg",
            "tiers": [
                {
                    "name": "GA",
                    "description": "Back of venue · Standing",
                    "zone": "ga",
                    "price": 199900,
                    "total_seats": 120,
                    "seats_available": 120,
                },
                {
                    "name": "VIP",
                    "description": "Elevated viewing deck · Express entry",
                    "zone": "vip",
                    "price": 349900,
                    "total_seats": 45,
                    "seats_available": 45,
                },
                {
                    "name": "Fanpit",
                    "description": "Closest to stage · Standing pit",
                    "zone": "fanpit",
                    "price": 499900,
                    "total_seats": 20,
                    "seats_available": 6,
                },
                {
                    "name": "Lounge",
                    "description": "Private bar & hospitality terrace",
                    "zone": "lounge",
                    "price": 799900,
                    "total_seats": 12,
                    "seats_available": 0,
                },
            ],
        },
        {
            "code": "PRATEEK-MUM-26",
            "name": "Prateek Kuhad — Silhouettes Tour",
            "venue": "Mahalaxmi Race Course, Mumbai",
            "category": "concert",
            "starts_at": now + timedelta(days=24),
            "image_url": "/images/events/concert-indie.jpg",
            "tiers": [
                {
                    "name": "GA",
                    "description": "Open lawn · Standing",
                    "zone": "ga",
                    "price": 149900,
                    "total_seats": 200,
                    "seats_available": 182,
                },
                {
                    "name": "VIP",
                    "description": "Raised platform · Dedicated bar",
                    "zone": "vip",
                    "price": 299900,
                    "total_seats": 60,
                    "seats_available": 44,
                },
                {
                    "name": "Fanpit",
                    "description": "Front of stage · Early access",
                    "zone": "fanpit",
                    "price": 449900,
                    "total_seats": 25,
                    "seats_available": 14,
                },
            ],
        },
        {
            "code": "DEVCONF-BLR-26",
            "name": "India AI & Cloud Summit 2026",
            "venue": "BIEC Convention Hall, Bengaluru",
            "category": "conference",
            "starts_at": now + timedelta(days=33),
            "image_url": "/images/events/conference-tech.jpg",
            "tiers": [
                {
                    "name": "Standard Pass",
                    "description": "Main keynote hall · Seated",
                    "zone": "seated",
                    "price": 249900,
                    "total_seats": 150,
                    "seats_available": 118,
                },
                {
                    "name": "Pro Workshop",
                    "description": "Hands-on labs + priority seating",
                    "zone": "vip",
                    "price": 599900,
                    "total_seats": 40,
                    "seats_available": 22,
                },
                {
                    "name": "Executive Lounge",
                    "description": "Speaker mixer & VIP lounge access",
                    "zone": "lounge",
                    "price": 999900,
                    "total_seats": 15,
                    "seats_available": 5,
                },
            ],
        },
        {
            "code": "IND-AUS-T20",
            "name": "India vs Australia — 3rd T20I",
            "venue": "M. Chinnaswamy Stadium, Bengaluru",
            "category": "sports",
            "starts_at": now + timedelta(days=45),
            "image_url": "/images/events/sports-cricket.jpg",
            "tiers": [
                {
                    "name": "Upper Stand",
                    "description": "Panoramic bowl view · Seated",
                    "zone": "ga",
                    "price": 150000,
                    "total_seats": 300,
                    "seats_available": 240,
                },
                {
                    "name": "Pavilion Terrace",
                    "description": "Mid-tier straight view · Seated",
                    "zone": "seated",
                    "price": 350000,
                    "total_seats": 90,
                    "seats_available": 38,
                },
                {
                    "name": "Hospitality Box",
                    "description": "AC suite · Meals & pitch-side deck",
                    "zone": "lounge",
                    "price": 850000,
                    "total_seats": 16,
                    "seats_available": 4,
                },
            ],
        },
        {
            "code": "ISL-FINAL-26",
            "name": "ISL Championship Final Night",
            "venue": "Salt Lake Stadium, Kolkata",
            "category": "sports",
            "starts_at": now + timedelta(days=58),
            "image_url": "/images/events/sports-football.jpg",
            "tiers": [
                {
                    "name": "North Stand",
                    "description": "Supporters end · Goal-line view",
                    "zone": "ga",
                    "price": 79900,
                    "total_seats": 400,
                    "seats_available": 310,
                },
                {
                    "name": "East Wing",
                    "description": "Touchline covered seating",
                    "zone": "seated",
                    "price": 189900,
                    "total_seats": 120,
                    "seats_available": 74,
                },
                {
                    "name": "Club Lounge",
                    "description": "VIP tunnel access & hospitality",
                    "zone": "vip",
                    "price": 420000,
                    "total_seats": 30,
                    "seats_available": 19,
                },
            ],
        },
        {
            "code": "ZAKIR-DEL-26",
            "name": "Zakir Khan — Papa Yaar Live",
            "venue": "Siri Fort Auditorium, New Delhi",
            "category": "theatre",
            "starts_at": now + timedelta(days=70),
            "image_url": "/images/events/theatre-comedy.jpg",
            "tiers": [
                {
                    "name": "Balcony",
                    "description": "Upper tier · Clear sightline",
                    "zone": "ga",
                    "price": 99900,
                    "total_seats": 80,
                    "seats_available": 52,
                },
                {
                    "name": "Orchestra",
                    "description": "Main floor · Reserved seating",
                    "zone": "seated",
                    "price": 179900,
                    "total_seats": 50,
                    "seats_available": 28,
                },
                {
                    "name": "Front Row",
                    "description": "Rows A–C · Closest to stage",
                    "zone": "fanpit",
                    "price": 299900,
                    "total_seats": 12,
                    "seats_available": 3,
                },
            ],
        },
        {
            "code": "COLDPLAY-AMD-26",
            "name": "Coldplay — Music of the Spheres",
            "venue": "Narendra Modi Stadium, Ahmedabad",
            "category": "concert",
            "starts_at": now + timedelta(days=88),
            "image_url": "/images/events/concert-edm.jpg",
            "tiers": [
                {
                    "name": "GA Floor",
                    "description": "Arena floor · Standing",
                    "zone": "ga",
                    "price": 350000,
                    "total_seats": 250,
                    "seats_available": 190,
                },
                {
                    "name": "Lower Bowl",
                    "description": "Reserved stadium seating",
                    "zone": "seated",
                    "price": 650000,
                    "total_seats": 100,
                    "seats_available": 42,
                },
                {
                    "name": "Infinity Pit",
                    "description": "Inside stage catwalk · Standing",
                    "zone": "fanpit",
                    "price": 1250000,
                    "total_seats": 24,
                    "seats_available": 7,
                },
            ],
        },
        {
            "code": "PAST-FEST-25",
            "name": "Monsoon Indie Showcase (Past Event)",
            "venue": "NCPA Tata Theatre, Mumbai",
            "category": "theatre",
            "starts_at": now - timedelta(days=30),
            "image_url": "/images/events/theatre-comedy.jpg",
            "tiers": [
                {
                    "name": "GA",
                    "description": "Standard auditorium seating",
                    "zone": "ga",
                    "price": 120000,
                    "total_seats": 50,
                    "seats_available": 20,
                },
                {
                    "name": "VIP",
                    "description": "Front orchestra seating",
                    "zone": "vip",
                    "price": 240000,
                    "total_seats": 15,
                    "seats_available": 5,
                },
            ],
        },
    ]


def seed_demo_data(db: Session) -> None:
    settings = get_settings()
    ensure_admin(db, settings.admin_email, settings.admin_password)

    demo_user = _ensure_user(
        db,
        email="demo@example.com",
        name="Tanay Koli",
        password="demo-password",
    )
    second_user = _ensure_user(
        db,
        email="riya@example.com",
        name="Riya Sharma",
        password="demo-password",
    )

    now = datetime.now(timezone.utc)
    events_by_code: dict[str, Event] = {}

    for spec in _demo_catalog(now):
        existing = db.scalar(select(Event).where(Event.code == spec["code"]))
        if existing is not None:
            events_by_code[spec["code"]] = existing
            continue

        tiers = [
            EventTier(
                name=t["name"],
                description=t["description"],
                zone=t["zone"],
                price=t["price"],
                total_seats=t["total_seats"],
                seats_available=t["seats_available"],
                sort_order=idx,
            )
            for idx, t in enumerate(spec["tiers"])
        ]
        event = Event(
            code=spec["code"],
            name=spec["name"],
            venue=spec["venue"],
            category=spec["category"],
            starts_at=spec["starts_at"],
            ticket_price=min(t.price for t in tiers),
            total_seats=sum(t.total_seats for t in tiers),
            seats_available=sum(t.seats_available for t in tiers),
            image_url=spec["image_url"],
            tiers=tiers,
        )
        db.add(event)
        db.flush()
        events_by_code[spec["code"]] = event

    sample_bookings = [
        (demo_user, "SUNBURN-BLR-26", "VIP", 2, "confirmed"),
        (demo_user, "ZAKIR-DEL-26", "Orchestra", 2, "confirmed"),
        (second_user, "PRATEEK-MUM-26", "GA", 3, "confirmed"),
    ]
    for user, code, tier_name, tickets, status in sample_bookings:
        event = events_by_code[code]
        tier = next((t for t in event.tiers if t.name == tier_name), None)
        if tier is None:
            continue
        exists = db.scalar(
            select(Booking).where(
                Booking.user_id == user.id,
                Booking.event_id == event.id,
                Booking.tier_id == tier.id,
            )
        )
        if exists is not None:
            continue
        db.add(
            Booking(
                user_id=user.id,
                event_id=event.id,
                tier_id=tier.id,
                tier_name=tier.name,
                tickets=tickets,
                unit_price=tier.price,
                total_price=tier.price * tickets,
                booked_at=now - timedelta(days=1),
                status=status,
            )
        )

    db.commit()


def main() -> None:
    session = SessionLocal()
    try:
        seed_demo_data(session)
        print("Demo data seeded: admin@example.com, demo@example.com, riya@example.com + 8 events")
    finally:
        session.close()


if __name__ == "__main__":
    main()
