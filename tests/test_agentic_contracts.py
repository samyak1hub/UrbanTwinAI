from datetime import datetime, timezone
from dataclasses import replace
import pytest
from ai_engine.agentic.contracts import Observation

def sample():
    return Observation("traffic", "speed", 30.0, "km/h", "SUMO", "simulation", datetime.now(timezone.utc), "Nagpur study area", "available")

def test_valid_evidence():
    assert sample().value == 30.0

@pytest.mark.parametrize("changes", [
    {"value": float("nan")}, {"value": float("inf")},
    {"value": None}, {"source": ""},
    {"observed_at": datetime(2026, 1, 1)},
    {"availability": "missing"},
    {"source_kind": "verified"},
])
def test_invalid_evidence(changes):
    with pytest.raises(ValueError):
        replace(sample(), **changes)

def test_missing_is_not_zero():
    obs = replace(sample(), availability="missing", value=None, observed_at=None)
    assert obs.value is None

def test_stale_preserves_provenance():
    obs = replace(sample(), availability="stale")
    assert obs.source == "SUMO"
