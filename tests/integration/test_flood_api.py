from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def test_flood_status():
    response = client.get("/api/v1/flood/status")
    assert response.status_code == 200
    data = response.json()
    assert data["roads"] == 2811
    assert data["available"] == 2810
    assert data["real_world_validated"] is False

def test_flood_scenario():
    response = client.get("/api/v1/flood/scenario")
    assert response.status_code == 200
    data = response.json()
    assert data["water_balance"]["residual_runoff_mm"] == 60
    assert len(data["roads"]) == 2811
    assert len({r["road_id"] for r in data["roads"]}) == 2811
    assert sum(r["score"] is None for r in data["roads"]) == 1
    assert all(0 <= r["score"] <= 100 for r in data["roads"] if r["score"] is not None)

def test_flood_dry_scenario():
    response = client.get("/api/v1/flood/scenario", params={"intensity_mm_h":0})
    assert response.status_code == 200
    assert all(r["score"] in (0,None) for r in response.json()["roads"])

def test_flood_invalid_parameters():
    for params in ({"intensity_mm_h":301},{"duration_minutes":0},{"runoff_coefficient":1.1},{"drainage_mm_h":-1}):
        assert client.get("/api/v1/flood/scenario",params=params).status_code == 422
