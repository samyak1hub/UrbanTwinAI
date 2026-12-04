from datetime import datetime, timezone
import pytest
from ai_engine.agentic.agents import SpecialistAgent, run_agents
from ai_engine.agentic.contracts import Observation

def observation(module="traffic", availability="available"):
    return Observation(module, "predicted_severe_roads", 12 if availability=="available" else None,
                       "roads", "SUMO", "simulation", datetime.now(timezone.utc),
                       "Replay network", availability)

def test_exchange():
    result = run_agents([observation()])
    assert result["coverage"]["available"] == 1
    assert result["agent_trace"][0]["sender"] == "traffic"
    assert result["human_review_required"] is True

def test_missing():
    result = run_agents([observation(availability="missing")])
    assert result["coverage"]["available"] == 0
    assert result["experiments"] == []

def test_wrong_specialist():
    with pytest.raises(ValueError):
        SpecialistAgent("flood").publish(observation())

def test_duplicate():
    with pytest.raises(ValueError):
        run_agents([observation(), observation()])


def test_graph():
    graph = run_agents([observation()])["knowledge_graph"]
    assert len(graph["nodes"]) == 5
    assert all(not edge["causal_validated"] for edge in graph["edges"])
    assert all(not edge["both_available"] for edge in graph["edges"])
    assert next(n for n in graph["nodes"] if n["id"] == "flood")["value"] is None

def test_graph_available_pair():
    graph = run_agents([observation(), observation("flood")])["knowledge_graph"]
    edge = next(e for e in graph["edges"] if e["source"] == "flood" and e["target"] == "traffic")
    assert edge["both_available"]
    assert edge["kind"] == "research_hypothesis"


def test_cascade():
    from ai_engine.agentic.cascade import simulate_cascade
    result = simulate_cascade("flood", 0.8, 0.5)
    assert result["scores"]["traffic"] == pytest.approx(0.4)
    assert result["scores"]["emergency"] == pytest.approx(0.2)
    assert result["scores"]["energy"] == pytest.approx(0.4)
    assert not result["real_world_validated"]

def test_cascade_zero_and_invalid():
    from ai_engine.agentic.cascade import simulate_cascade
    assert all(v == 0 for v in simulate_cascade("flood", 0)["scores"].values())
    assert simulate_cascade("flood", 1, 0)["paths"] == []
    for value in (-1, 2, float("nan")):
        with pytest.raises(ValueError):
            simulate_cascade("flood", value)


def test_cascade_api():
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from backend.app.routers.agentic import router
    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)
    response = client.get("/api/v1/agentic/cascade?origin=flood&stress=0.8&transfer=0.5")
    assert response.status_code == 200
    assert response.json()["scores"]["emergency"] == pytest.approx(0.2)
    assert response.headers["cache-control"] == "no-store"
    for query in ("origin=unknown", "stress=2", "transfer=-1"):
        assert client.get("/api/v1/agentic/cascade?" + query).status_code == 422
