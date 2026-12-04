from datetime import datetime, timezone
from fastapi import FastAPI
from fastapi.testclient import TestClient
from backend.app.routers.agentic import router, collect
from ai_engine.agentic import adapters

app = FastAPI()
app.include_router(router)
client = TestClient(app)

def test_invalid_scenario():
    assert client.get("/api/v1/agentic/scenario?traffic_scenario=invalid").status_code == 422

def test_invalid_minute():
    assert client.get("/api/v1/agentic/scenario?minute=240").status_code == 422

def test_invalid_rainfall():
    assert client.get("/api/v1/agentic/scenario?rainfall=-1").status_code == 422

def test_provider_failure():
    def fail():
        raise OSError("Provider unavailable")
    obs = collect(fail, adapters.environment, datetime.now(timezone.utc))
    assert obs.availability == "missing"
    assert obs.value is None

def test_successful_collection():
    obs = collect(lambda: {"mean_score":20, "available":5}, adapters.flood, datetime.now(timezone.utc))
    assert obs.value == 20
