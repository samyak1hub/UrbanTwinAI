from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)
URL = "/api/v1/intelligence/scenario"

def test_dry_scenario():
    data = client.get(URL).json()
    assert data["mobility"]["illustrative_disruption_index"] == 0
    assert data["real_world_validated"] is False

def test_rainfall_propagation():
    data = client.get(URL, params={"rainfall_mm_h":45,"drainage_capacity_mm_h":30,"exposed_road_fraction":0.4}).json()
    assert data["environment"]["rainfall_excess_mm_h"] == 15
    assert data["flood"]["illustrative_drainage_stress"] == 0.5
    assert data["mobility"]["illustrative_disruption_index"] == 0.2
    assert data["response"]["routing_executed"] is False

def test_input_bounds():
    for params in [{"rainfall_mm_h":-1},{"drainage_capacity_mm_h":0},{"exposed_road_fraction":2}]:
        assert client.get(URL,params=params).status_code == 422
