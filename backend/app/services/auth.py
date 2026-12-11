"""Authentication business rules."""

from __future__ import annotations

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.errors import AppError
from app.models import User
from app.repositories.users import UserRepository
from app.schemas.user import UserCreate, UserLogin
from app.security import hash_password, verify_password


class AuthService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.users = UserRepository(db)

    def register(self, data: UserCreate) -> User:
        email = data.email.strip().lower()
        if self.users.get_by_email(email) is not None:
            raise AppError(
                "EMAIL_TAKEN", "An account with this email already exists", 409
            )

        user = User(
            email=email,
            name=data.name.strip(),
            password_hash=hash_password(data.password),
            role="user",
        )
        self.users.add(user)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise AppError(
                "EMAIL_TAKEN", "An account with this email already exists", 409
            )
        self.db.refresh(user)
        return user

    def authenticate(self, data: UserLogin) -> User:
        user = self.users.get_by_email(data.email.strip().lower())
        if user is None or not verify_password(data.password, user.password_hash):
            raise AppError("INVALID_CREDENTIALS", "Invalid email or password", 401)
        return user
