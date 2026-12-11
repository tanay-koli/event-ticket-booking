"""Password hashing, JWT issuing and auth dependencies."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

import bcrypt
import jwt
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.errors import AppError
from app.models import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login", auto_error=False)


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(
            password.encode("utf-8"), password_hash.encode("utf-8")
        )
    except ValueError:
        return False


def create_access_token(
    *,
    subject: str,
    role: str,
    expires_minutes: int | None = None,
    now: datetime | None = None,
) -> str:
    settings = get_settings()
    issued = now or datetime.now(timezone.utc)
    minutes = (
        settings.jwt_expiry_minutes if expires_minutes is None else expires_minutes
    )
    payload = {
        "sub": subject,
        "role": role,
        "exp": issued + timedelta(minutes=minutes),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict[str, Any]:
    settings = get_settings()
    return jwt.decode(
        token, settings.jwt_secret, algorithms=[settings.jwt_algorithm]
    )


def get_current_user(
    token: str | None = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    if not token:
        raise AppError("UNAUTHORIZED", "Authentication required", 401)
    try:
        payload = decode_access_token(token)
    except jwt.PyJWTError:
        raise AppError("UNAUTHORIZED", "Invalid or expired token", 401)

    try:
        user_id = int(payload.get("sub"))
    except (TypeError, ValueError):
        raise AppError("UNAUTHORIZED", "Invalid token subject", 401)

    user = db.get(User, user_id)
    if user is None:
        raise AppError("UNAUTHORIZED", "User no longer exists", 401)
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != "admin":
        raise AppError("FORBIDDEN", "Admin privileges required", 403)
    return user
