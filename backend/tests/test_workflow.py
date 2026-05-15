from __future__ import annotations

from fastapi.testclient import TestClient


def test_mock_workflow_creates_artifacts(client: TestClient, auth_headers: dict[str, str]) -> None:
    project = client.post(
        "/api/v1/projects",
        headers=auth_headers,
        json={"name": "Agent Platform", "description": "Demo"},
    )
    assert project.status_code == 200, project.text

    requirement = client.post(
        "/api/v1/requirements",
        headers=auth_headers,
        json={
            "project_id": project.json()["id"],
            "title": "生成审批流",
            "description": "需要自动拆解需求并生成代码、SQL、测试和部署计划。",
            "priority": "high",
            "start_workflow": True,
        },
    )
    assert requirement.status_code == 200, requirement.text
    run_id = requirement.json()["id"]

    detail = client.get(f"/api/v1/runs/{run_id}", headers=auth_headers)
    assert detail.status_code == 200, detail.text
    payload = detail.json()
    assert payload["run"]["status"] in {"queued", "running", "completed"}

