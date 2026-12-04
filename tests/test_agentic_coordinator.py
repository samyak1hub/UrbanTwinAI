from datetime import datetime, timezone
import pytest
from ai_engine.agentic import adapters
from ai_engine.agentic.coordinator import coordinate

NOW = datetime(2026, 12, 4, tzinfo=timezone.utc)

def test_empty():
    result = coordinate([])
    assert result["coverage"]["available"] == 0
    assert len(result["unavailable_modules"]) == 5
    assert not result["experiments"]

def test_combined_mobility():
    traffic = adapters.traffic(dict(status="ready", predicted_severe_roads=3), NOW)
    flood = adapters.flood(dict(mean_score=40, available=12), NOW)
    result = coordinate([traffic, flood])
    assert result["experiments"][0]["id"] == "mobility_stress"
    assert result["human_review_required"]
    assert not result["real_world_validated"]

def test_missing_flood():
    traffic = adapters.traffic(dict(status="ready", predicted_severe_roads=3), NOW)
    assert not coordinate([traffic, adapters.flood({}, NOW)])["experiments"]

def test_duplicate():
    obs = adapters.flood({}, NOW)
    with pytest.raises(ValueError):
        coordinate([obs, obs])

def test_stale_energy():
    obs = adapters.energy(dict(mode="historical_forecast_replay", balance=dict(complete=True, totals={"deficit_kwh":10}, rows=[{"interval_end_utc":NOW.isoformat()}])))
    assert not coordinate([obs])["experiments"]
