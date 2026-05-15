from __future__ import annotations

from fastapi.testclient import TestClient


def test_knowledge_search_with_mock_embeddings(client: TestClient, auth_headers: dict[str, str]) -> None:
    created = client.post(
        "/api/v1/knowledge",
        headers=auth_headers,
        json={
            "title": "发布规范",
            "content": "上线前必须执行数据库迁移、灰度发布和错误率监控。",
            "source": "manual",
        },
    )
    assert created.status_code == 200, created.text

    search = client.get("/api/v1/knowledge/search", headers=auth_headers, params={"q": "灰度发布"})
    assert search.status_code == 200, search.text
    assert search.json()[0]["title"] == "发布规范"

