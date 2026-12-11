from __future__ import annotations

from app.security import verify_password


def test_seed_creates_admin(session_factory):
    from scripts.seed_admin import ensure_admin

    session = session_factory()
    try:
        user = ensure_admin(session, "Admin@Example.com", "password123")
        assert user.role == "admin"
        assert user.email == "admin@example.com"
        assert verify_password("password123", user.password_hash)
    finally:
        session.close()


def test_seed_is_idempotent(session_factory):
    from scripts.seed_admin import ensure_admin

    session = session_factory()
    try:
        first = ensure_admin(session, "admin@example.com", "password123")
        first_id = first.id
    finally:
        session.close()

    session = session_factory()
    try:
        second = ensure_admin(session, "admin@example.com", "password123")
        assert second.id == first_id
    finally:
        session.close()
