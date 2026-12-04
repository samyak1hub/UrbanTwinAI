from fastapi import FastAPI
from fastapi.testclient import TestClient
from backend.app.routers.emergency import router

def test_emergency_lifecycle(tmp_path, monkeypatch):
    monkeypatch.setenv("EMERGENCY_DB_PATH", str(tmp_path / "incidents.sqlite3"))
    monkeypatch.delenv("EMERGENCY_RESEARCH_TOKEN", raising=False)
    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)
    url = "/api/v1/emergency/incidents"
    assert client.get(url).status_code == 503
    monkeypatch.setenv("EMERGENCY_RESEARCH_TOKEN", "test-only-token")
    assert client.get(url).status_code == 401
    headers = {"Authorization": "Bearer test-only-token"}
    assert client.get(url, headers=headers).json()["incidents"] == []
    item = {"kind": "Medical", "severity": "High", "lat": 21.15, "lon": 79.09}
    assert client.post(url, headers=headers, json={**item, "lat": 0}).status_code == 422
    assert client.post(url, headers=headers, json={**item, "kind": "Unknown"}).status_code == 422
    response = client.post(url, headers=headers, json=item)
    assert response.status_code == 201
    row = response.json()
    assert row["status"] == "Open"
    assert row["created_at"]
    with TestClient(app) as second:
        assert second.get(url, headers=headers).json()["incidents"][0]["id"] == row["id"]
        resolve = f"{url}/{row['id']}/resolve"
        result = second.post(resolve, headers=headers)
        assert result.status_code == 200
        assert result.json()["status"] == "Resolved"
        assert result.json()["resolved_at"]
        assert second.post(resolve, headers=headers).json()["resolved_at"] == result.json()["resolved_at"]
        assert second.post(f"{url}/99999/resolve", headers=headers).status_code == 404
