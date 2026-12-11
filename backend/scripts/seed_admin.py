"""Create (or promote) an admin user from ADMIN_EMAIL and ADMIN_PASSWORD.

Run from the backend directory:  python -m scripts.seed_admin
"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import SessionLocal
from app.models import User
from app.security import hash_password


def ensure_admin(db: Session, email: str, password: str) -> User:
    normalized = email.strip().lower()
    existing = db.scalar(select(User).where(User.email == normalized))
    if existing is not None:
        if existing.role != "admin":
            existing.role = "admin"
            db.commit()
            db.refresh(existing)
        return existing

    user = User(
        email=normalized,
        name="Administrator",
        password_hash=hash_password(password),
        role="admin",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def main() -> None:
    settings = get_settings()
    session = SessionLocal()
    try:
        admin = ensure_admin(session, settings.admin_email, settings.admin_password)
        print(f"Admin ready: {admin.email}")
    finally:
        session.close()


if __name__ == "__main__":
    main()
