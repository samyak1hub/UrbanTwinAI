import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from backend.app.routers import agentic

app = FastAPI()
app.include_router(agentic.router)
client = TestClient(app)
URL = "/api/v1/agentic/scenario"


@pytest.mark.parametrize("field,value", [
    ("duration_minutes", 0), ("duration_minutes", -1),
    ("duration_minutes", 1441), ("runoff_coefficient", -.01),
    ("runoff_coefficient", 1.01), ("drainage_mm_h", -1),
    ("drainage_mm_h", 301), ("rainfall", -1), ("rainfall", 301),
    ("maximum_speed_reduction", -.01), ("maximum_speed_reduction", .91),
])
def test_invalid_assumptions(field, value):
    response = client.get(URL, params={field: value})
    assert response.status_code == 422
    assert any(error["loc"][-1] == field for error in response.json()["detail"])


def test_integrated_scenario(monkeypatch):
    from ai_engine.traffic import inference
    from backend.app.routers import flood, environment, energy

    calls = []
    def flood_stub(*args):
        calls.append(args)
        return {"available": True, "roads": [{"road_id": "a", "score": 80}]}

    monkeypatch.setattr(flood, "scenario", flood_stub)
    monkeypatch.setattr(inference, "predict_frame", lambda *args: {
        "status": "ready", "predictions": [
            {"road_id": "a", "speed_kmh": 40},
            {"road_id": "b", "speed_kmh": 60},
        ]})
    monkeypatch.setattr(environment.service, "get", lambda: {})
    monkeypatch.setattr(energy, "scenario", lambda *args: {})
    for name in ("traffic", "flood", "environment", "energy", "emergency"):
        monkeypatch.setattr(agentic.adapters, name, lambda *args: {})
    monkeypatch.setattr(agentic, "run_agents", lambda observations: {})
    response = client.get(URL, params={
        "rainfall": 80, "duration_minutes": 180,
        "runoff_coefficient": .6, "drainage_mm_h": 25,
        "maximum_speed_reduction": .5,
    })
    assert response.status_code == 200
    assert calls == [(80, 180, .6, 25)]
    assert response.headers["Cache-Control"] == "no-store"
    result = response.json()
    assert result["scenario"]["duration_minutes"] == 180
    assert result["scenario"]["runoff_coefficient"] == .6
    assert result["scenario"]["drainage_mm_h"] == 25
    impact = result["mobility_impact"]
    assert impact["status"] == "available"
    assert impact["matched_roads"] == 1
    assert impact["unavailable_roads"] == 1
    assert impact["mean_baseline_speed_kmh"] == 40
    assert impact["mean_scenario_speed_kmh"] == pytest.approx(24)
    assert impact["mean_speed_reduction_kmh"] == pytest.approx(16)
    assert impact["real_world_validated"] is False
