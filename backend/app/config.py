"""Application settings loaded from the environment or a local .env file."""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    database_url: str = "sqlite:///./event_booking.db"
    jwt_secret: str = "dev-secret-change-me"
    jwt_algorithm: str = "HS256"
    jwt_expiry_minutes: int = 60
    admin_email: str = "admin@example.com"
    admin_password: str = "admin-password"
    cors_origins: str = "http://localhost:5173"


def get_settings() -> Settings:
    """Return a fresh Settings instance (allows tests to override via env)."""
    return Settings()
