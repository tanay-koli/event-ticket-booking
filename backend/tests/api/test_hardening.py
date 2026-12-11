from __future__ import annotations


def test_validation_error_uses_error_envelope(client):
    response = client.post(
        "/api/auth/register", json={"name": "Ada", "email": "a@example.com"}
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_unknown_route_uses_error_envelope(client):
    response = client.get("/api/does-not-exist")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


def test_cors_adds_allow_origin_on_get(client):
    response = client.get(
        "/api/health", headers={"Origin": "http://localhost:5173"}
    )

    assert response.headers.get("access-control-allow-origin") == (
        "http://localhost:5173"
    )


def test_cors_preflight_allows_frontend(client):
    response = client.options(
        "/api/health",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == (
        "http://localhost:5173"
    )
