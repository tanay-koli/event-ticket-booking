from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.clock import get_clock
from app.database import get_db
from app.errors import register_exception_handlers
from app.models import User
from app.security import create_access_token, get_current_user, require_admin

REGISTER = "/api/auth/register"
LOGIN = "/api/auth/login"


def _register_payload(**overrides):
    data = {"name": "Ada", "email": "ada@example.com", "password": "supersecret"}
    data.update(overrides)
    return data


def _create_user(session_factory, email="u@example.com", role="user"):
    session = session_factory()
    user = User(email=email, name="U", password_hash="x", role=role)
    session.add(user)
    session.commit()
    user_id = user.id
    session.close()
    return user_id


def _protected_client(session_factory, clock):
    app = FastAPI()
    register_exception_handlers(app)

    @app.get("/protected")
    def protected(user=Depends(get_current_user)):
        return {"email": user.email}

    @app.get("/admin")
    def admin(user=Depends(require_admin)):
        return {"email": user.email}

    def _db():
        session = session_factory()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = _db
    app.dependency_overrides[get_clock] = lambda: clock
    return TestClient(app)


# --- registration -----------------------------------------------------------


def test_register_creates_normal_user(client):
    response = client.post(REGISTER, json=_register_payload())

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "ada@example.com"
    assert body["name"] == "Ada"
    assert body["role"] == "user"
    assert "id" in body
    assert "password" not in body
    assert "password_hash" not in body


def test_register_rejects_duplicate_email(client):
    client.post(REGISTER, json=_register_payload())

    response = client.post(REGISTER, json=_register_payload(name="Other"))

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "EMAIL_TAKEN"


def test_register_rejects_missing_password(client):
    response = client.post(REGISTER, json={"name": "Ada", "email": "a@example.com"})

    assert response.status_code == 422


def test_register_rejects_short_password(client):
    response = client.post(REGISTER, json=_register_payload(password="short"))

    assert response.status_code == 422


def test_register_always_creates_a_normal_user(client):
    response = client.post(REGISTER, json=_register_payload(role="admin"))

    assert response.status_code == 201
    assert response.json()["role"] == "user"


# --- login ------------------------------------------------------------------


def test_login_returns_token_and_user(client):
    client.post(REGISTER, json=_register_payload())

    response = client.post(
        LOGIN, json={"email": "ada@example.com", "password": "supersecret"}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["access_token"]
    assert body["user"]["email"] == "ada@example.com"


def test_login_rejects_wrong_password(client):
    client.post(REGISTER, json=_register_payload())

    response = client.post(
        LOGIN, json={"email": "ada@example.com", "password": "wrongpass"}
    )

    assert response.status_code == 401


def test_login_rejects_unknown_email(client):
    response = client.post(
        LOGIN, json={"email": "nobody@example.com", "password": "supersecret"}
    )

    assert response.status_code == 401


def test_login_rejects_missing_fields(client):
    response = client.post(LOGIN, json={"email": "ada@example.com"})

    assert response.status_code == 422


# --- protected dependencies -------------------------------------------------


def test_protected_requires_a_token(session_factory, clock):
    http = _protected_client(session_factory, clock)

    response = http.get("/protected")

    assert response.status_code == 401


def test_protected_accepts_valid_token(session_factory, clock):
    user_id = _create_user(session_factory, email="ok@example.com")
    token = create_access_token(subject=str(user_id), role="user")
    http = _protected_client(session_factory, clock)

    response = http.get("/protected", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    assert response.json()["email"] == "ok@example.com"


def test_protected_rejects_tampered_token(session_factory, clock):
    user_id = _create_user(session_factory)
    token = create_access_token(subject=str(user_id), role="user")
    http = _protected_client(session_factory, clock)

    response = http.get(
        "/protected", headers={"Authorization": f"Bearer {token}tampered"}
    )

    assert response.status_code == 401


def test_protected_rejects_expired_token(session_factory, clock):
    user_id = _create_user(session_factory)
    past = datetime.now(timezone.utc) - timedelta(hours=2)
    token = create_access_token(
        subject=str(user_id), role="user", expires_minutes=1, now=past
    )
    http = _protected_client(session_factory, clock)

    response = http.get("/protected", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 401


def test_admin_route_forbidden_for_normal_user(session_factory, clock):
    user_id = _create_user(session_factory, role="user")
    token = create_access_token(subject=str(user_id), role="user")
    http = _protected_client(session_factory, clock)

    response = http.get("/admin", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 403


def test_admin_route_allows_admin(session_factory, clock):
    user_id = _create_user(session_factory, role="admin")
    token = create_access_token(subject=str(user_id), role="admin")
    http = _protected_client(session_factory, clock)

    response = http.get("/admin", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
