from __future__ import annotations

from fastapi.testclient import TestClient


def test_register_and_login(client: TestClient) -> None:
    register = client.post(
        "/api/v1/auth/register",
        json={
            "email": "owner@example.com",
            "password": "ChangeMe123!",
            "full_name": "Owner",
            "organization_name": "Demo Org",
        },
    )
    assert register.status_code == 200
    payload = register.json()
    assert payload["access_token"]
    assert payload["organizations"][0]["name"] == "Demo Org"

    login = client.post(
        "/api/v1/auth/login",
        json={"email": "owner@example.com", "password": "ChangeMe123!"},
    )
    assert login.status_code == 200
    assert login.json()["user"]["email"] == "owner@example.com"

