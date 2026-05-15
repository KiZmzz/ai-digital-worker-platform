from __future__ import annotations

from fastapi.testclient import TestClient


def test_requires_organization_membership(client: TestClient, auth_headers: dict[str, str]) -> None:
    response = client.get(
        "/api/v1/projects",
        headers={**auth_headers, "X-Organization-Id": "not-a-real-org"},
    )
    assert response.status_code == 403

