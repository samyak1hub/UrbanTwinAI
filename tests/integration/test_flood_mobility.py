from fastapi.testclient import TestClient
from backend.app.main import app
from ai_engine.flood.mobility import couple

def test_missing_and_zero_speed():
    rows = couple([{"road_id":"a","speed_kmh":0},{"road_id":"b","speed_kmh":20}], {"a":100}, .5)
    assert rows[0]["scenario_speed_kmh"] == 0
    assert rows[1]["scenario_speed_kmh"] is None

def test_mobility_overlay():
    client = TestClient(app)
    dry = client.get("/api/v1/flood/mobility",params={"intensity_mm_h":0})
    wet = client.get("/api/v1/flood/mobility",params={"intensity_mm_h":100})
    assert dry.status_code == wet.status_code == 200
    d,w = dry.json(),wet.json()
    assert d["matched_roads"] > 0
    assert d["matched_roads"] == w["matched_roads"]
    assert w["real_world_validated"] is False
    assert w["matched_roads"] + w["unavailable_roads"] == w["traffic_roads"]
    assert any(r["assumed_speed_reduction_fraction"] > 0 for r in w["roads"] if r["status"]=="available")
    for a,b in zip(d["roads"],w["roads"]):
        assert a["road_id"] == b["road_id"]
        if a["status"]=="available":
            assert a["scenario_speed_kmh"] == a["baseline_speed_kmh"]
            assert 0 <= b["scenario_speed_kmh"] <= a["scenario_speed_kmh"]
        else:
            assert b["scenario_speed_kmh"] is None
    assert client.get("/api/v1/flood/mobility",params={"maximum_speed_reduction":1}).status_code == 422
