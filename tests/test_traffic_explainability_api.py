from fastapi import FastAPI
from fastapi.testclient import TestClient
from backend.app.routers.traffic_ai import router
from ai_engine.traffic import explainability, local_explainability

app = FastAPI()
app.include_router(router)
client = TestClient(app)
BASE = "/api/v1/traffic/ai/explain"


def test_global(monkeypatch):
    monkeypatch.setattr(explainability, "global_importance", lambda: {"scope": "global"})
    response = client.get(BASE + "/global")
    assert response.status_code == 200
    assert response.json() == {"scope": "global"}
    assert response.headers["cache-control"] == "no-store"


def test_road(monkeypatch):
    monkeypatch.setattr(local_explainability, "explain_road",
                        lambda s, m, r: {"status": "ready", "road_id": r, "minute": m})
    response = client.get(BASE + "/road", params={"road_id": "edge", "minute": 60})
    assert response.status_code == 200
    assert response.json()["road_id"] == "edge"
    assert response.headers["cache-control"] == "no-store"


def test_invalid_inputs():
    assert client.get(BASE + "/road").status_code == 422
    assert client.get(BASE + "/road", params={"road_id": "edge", "minute": 241}).status_code == 422


def test_unavailable(monkeypatch):
    monkeypatch.setattr(local_explainability, "explain_road",
                        lambda *args: {"status": "unavailable", "reason": "No replay observation"})
    assert client.get(BASE + "/road", params={"road_id": "edge"}).json()["status"] == "unavailable"


def test_service_failure(monkeypatch):
    def fail():
        raise RuntimeError("private detail")
    monkeypatch.setattr(explainability, "global_importance", fail)
    response = client.get(BASE + "/global")
    assert response.status_code == 503
    assert "private detail" not in response.text
