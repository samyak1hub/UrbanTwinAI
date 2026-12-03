import pytest

from fastapi.testclient import TestClient
from backend.app.main import app
from ai_engine.traffic import inference as ai


BASE = "/api/v1/traffic/ai"


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_health(client):

    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_project_info(client):

    response = client.get("/api/v1/info")

    assert response.status_code == 200
    assert response.json()["project"] == "UrbanTwin AI"


def test_city(client):

    response = client.get("/api/v1/city")

    assert response.status_code == 200
    assert response.json()["name"] == "Nagpur"


def test_modules(client):

    response = client.get("/api/v1/modules")

    assert response.status_code == 200
    assert len(response.json()["modules"]) == 8


def test_ai_status(client):

    response = client.get(f"{BASE}/status")

    assert response.status_code == 200
    assert response.json()["status"] == "ready"
    assert response.json()["real_world_validated"] is False


def test_model_performance(client):

    response = client.get(f"{BASE}/performance")

    assert response.status_code == 200
    assert isinstance(response.json(), dict)
    assert response.json() == ai.model_performance()


def test_scenarios(client):

    response = client.get(f"{BASE}/scenarios")

    assert response.status_code == 200

    result = response.json()

    assert len(result["scenarios"]) == 6
    assert result["prediction_horizon_minutes"] == 5
    assert result["real_time_traffic"] is False

    for scenario in result["scenarios"]:
        assert scenario["last_forecast_minute"] == 235


@pytest.mark.parametrize(
    "scenario",
    [
        "afternoon",
        "early_morning",
        "evening_rush",
        "morning_rush",
        "night",
        "variable_demand"
    ]
)
def test_forecast(client, scenario):

    response = client.get(
        f"{BASE}/forecast",
        params={"scenario": scenario, "minute": 60}
    )

    assert response.status_code == 200

    assert response.headers["content-type"].startswith(
        "application/json"
    )

    result = response.json()

    assert result["status"] == "ready"
    assert result["scenario"] == scenario
    assert result["forecast_minute"] == 65

    assert len(result["predictions"]) == (
        result["observed_roads"]
    )


def test_individual_road(client):

    response = client.get(
        f"{BASE}/road",
        params={
            "scenario": "morning_rush",
            "minute": 60,
            "road_id": str(ai.get_minute_frame("morning_rush", 60).iloc[0]["road_id"])
        }
    )

    assert response.status_code == 200
    assert len(response.json()["predictions"]) == 1


def test_missing_road(client):

    response = client.get(
        f"{BASE}/road",
        params={"road_id": "nonexistent-road"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "unavailable"


def test_invalid_scenario(client):

    response = client.get(
        f"{BASE}/forecast",
        params={"scenario": "invalid"}
    )

    assert response.status_code == 400


@pytest.mark.parametrize("minute", [236, 240])
def test_forecast_boundary(client, minute):

    response = client.get(
        f"{BASE}/forecast",
        params={"minute": minute}
    )

    assert response.status_code == 400


@pytest.mark.parametrize("minute", [0, 241, "invalid"])
def test_invalid_minute(client, minute):

    response = client.get(
        f"{BASE}/forecast",
        params={"minute": minute}
    )

    assert response.status_code == 422


def test_missing_road_parameter(client):

    response = client.get(f"{BASE}/road")

    assert response.status_code == 422


def test_api_cache_behavior(client):

    ai.clear_forecast_cache()

    cold = client.get(f"{BASE}/forecast")
    warm = client.get(f"{BASE}/forecast")

    assert cold.status_code == 200
    assert warm.status_code == 200

    first = cold.json()
    second = warm.json()

    assert first["inference_ms"] > 0
    assert second["inference_ms"] == 0

    first.pop("inference_ms")
    second.pop("inference_ms")

    assert first == second
