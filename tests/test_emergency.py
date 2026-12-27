import os
from multiprocessing import get_context

from fastapi import FastAPI
from fastapi.testclient import TestClient

from ai_engine.config import city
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


def test_incident_persistence_in_testville(tmp_path, monkeypatch):
    db_path = tmp_path / "testville.sqlite3"
    monkeypatch.setenv("URBANTWIN_CONFIG", "config/testville.json")
    monkeypatch.setenv("EMERGENCY_DB_PATH", str(db_path))
    monkeypatch.delenv("EMERGENCY_RESEARCH_TOKEN", raising=False)

    # The router binds its bounds at import. A spawned worker reads Testville's
    # configuration without changing the Nagpur router in this process.
    with get_context("spawn").Pool(1) as pool:
        pool.apply_async(_check_testville_incidents).get(timeout=30)
    assert db_path.is_file()


def _check_testville_incidents():
    app = FastAPI()
    app.include_router(router)
    url = "/api/v1/emergency/incidents"
    testville = city()
    assert testville["name"] == "Testville"
    lat, lon = testville["latitude"], testville["longitude"]
    south, west, north, east = testville["bounds"]
    incident = {"kind": "Medical", "severity": "High", "lat": lat, "lon": lon}
    token = "test-only-token"
    headers = {"Authorization": f"Bearer {token}"}

    with TestClient(app) as client:
        assert client.post(url, headers=headers, json=incident).status_code == 503
        os.environ["EMERGENCY_RESEARCH_TOKEN"] = token
        assert client.post(url, json=incident).status_code == 401

        for bad_lat, bad_lon in [
            (21.15, 79.09),  # Valid in the Nagpur lifecycle test.
            (south - 0.001, lon),
            (north + 0.001, lon),
            (lat, west - 0.001),
            (lat, east + 0.001),
        ]:
            invalid = {**incident, "lat": bad_lat, "lon": bad_lon}
            rejected = client.post(url, headers=headers, json=invalid)
            assert rejected.status_code == 422, (invalid, rejected.text)

        response = client.post(url, headers=headers, json=incident)
        assert response.status_code == 201, response.text
        created = response.json()
        assert created["id"] > 0
        assert created["status"] == "Open"
        for key, value in incident.items():
            assert created[key] == value

    with TestClient(app) as second:
        response = second.get(url, headers=headers)
        assert response.status_code == 200, response.text
        listing = response.json()
        assert listing["simulation_only"] is True
        assert listing["incidents"] == [created]
