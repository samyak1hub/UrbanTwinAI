"""Exercise the deployed router in both startup configurations."""
from fastapi.testclient import TestClient
from ai_engine.traffic import inference, monitoring
from backend.app.main import app


def test_monitoring_endpoint_and_cache(monkeypatch):
    path = "/api/v1/traffic/ai"
    with TestClient(app) as client:
        if monitoring.monitor is None:
            assert path + "/monitoring" not in app.openapi()["paths"]
            return
        monkeypatch.setattr(monitoring.monitor, "groups", {})
        inference.clear_forecast_cache()
        try:
            for _ in range(2):
                response = client.get(path + "/forecast?scenario=morning_rush&minute=60")
                assert response.status_code == 200
            status = client.get(path + "/monitoring").json()
            group = status["scenarios"]["morning_rush"]
            assert group["frames"] == 1
            assert group["road_predictions"] == response.json()["observed_roads"]
        finally:
            inference.clear_forecast_cache()
