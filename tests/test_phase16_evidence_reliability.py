import pytest
from fastapi import HTTPException
from backend.app.routers.agentic import emergency_evidence
from backend.app.routers import emergency
from ai_engine.energy.weather import SolarWeatherService, WeatherUnavailable
from ai_engine.agentic import adapters

def test_anonymous_does_not_open_store(monkeypatch):
    def forbidden():
        pytest.fail("Anonymous request accessed protected store")
    monkeypatch.setattr(emergency, "database", forbidden)
    assert emergency_evidence("") == {}

def test_invalid_token(monkeypatch):
    monkeypatch.setenv("EMERGENCY_RESEARCH_TOKEN", "test-token")
    with pytest.raises(HTTPException) as exc:
        emergency_evidence("Bearer wrong")
    assert exc.value.status_code == 401

def test_disabled_store(monkeypatch):
    monkeypatch.delenv("EMERGENCY_RESEARCH_TOKEN", raising=False)
    with pytest.raises(HTTPException) as exc:
        emergency_evidence("Bearer test-token")
    assert exc.value.status_code == 503

def test_authorized_empty_store(monkeypatch, tmp_path):
    monkeypatch.setenv("EMERGENCY_RESEARCH_TOKEN", "test-token")
    monkeypatch.setenv("EMERGENCY_DB_PATH", str(tmp_path / "incidents.sqlite3"))
    assert emergency_evidence("Bearer test-token") == {"simulation_only": True, "incidents": []}

def test_weather_failure_retains_cache():
    def fail(*args, **kwargs):
        raise OSError("offline")
    service = SolarWeatherService(opener=fail, clock=lambda: 1000)
    service.cached = {"retrieved_utc": "2026-01-01T00:00:00+00:00"}
    assert service.get()["mode"] == "cached_forecast"
    assert service.get()["mode"] == "cached_forecast"
    assert "mode" not in service.cached

def test_weather_failure_without_cache():
    def fail(*args, **kwargs):
        raise OSError("offline")
    service = SolarWeatherService(opener=fail, clock=lambda: 1000)
    with pytest.raises(WeatherUnavailable):
        service.get()

@pytest.mark.parametrize("mode,expected", [("cached_forecast","stale"), ("historical_forecast_replay","stale"), ("live_forecast","available")])
def test_energy_provenance(mode, expected):
    result = adapters.energy({"mode": mode, "balance": {"complete": True, "totals": {"deficit_kwh": 1}, "rows": [{"interval_end_utc": "2026-01-01T00:00:00+00:00"}]}})
    assert result.availability == expected
