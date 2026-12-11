"""Authentication endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.user import TokenResponse, UserCreate, UserLogin, UserPublic
from app.security import create_access_token
from app.services.auth import AuthService

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserPublic,
    status_code=status.HTTP_201_CREATED,
)
def register(
    data: UserCreate, db: Session = Depends(get_db)
) -> UserPublic:
    return AuthService(db).register(data)


@router.post("/login", response_model=TokenResponse)
def login(data: UserLogin, db: Session = Depends(get_db)) -> TokenResponse:
    user = AuthService(db).authenticate(data)
    token = create_access_token(subject=str(user.id), role=user.role)
    return TokenResponse(
        access_token=token, user=UserPublic.model_validate(user)
    )
