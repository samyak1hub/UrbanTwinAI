import math
import pandas as pd
import pytest
from sklearn.ensemble import RandomForestClassifier
from ai_engine.traffic import inference
from ai_engine.traffic.local_explainability import explain_road


@pytest.fixture
def replay(monkeypatch):
    features = ["speed", "density"]
    X = pd.DataFrame({"speed": [1, 2, 3, 4, 5, 6, 7, 8],
                      "density": [8, 7, 6, 5, 4, 3, 2, 1]})
    model = RandomForestClassifier(n_estimators=8, random_state=42).fit(X, [0, 0, 1, 1, 2, 2, 3, 3])
    frame = X.iloc[:1].assign(road_id="road-a")
    monkeypatch.setattr(inference, "load_model", lambda: (model, features, {
        "model_file": "random_forest.joblib", "model_name": "Random Forest", "sha256": "test"}))
    monkeypatch.setattr(inference, "scenario_info", lambda _: {"available_minutes": [60], "last_minute": 65})
    monkeypatch.setattr(inference, "get_minute_frame", lambda *_: frame)
    return model, frame, features


def test_additivity(replay):
    model, frame, features = replay
    result = explain_road("test", 60, "road-a")
    assert result["status"] == "ready"
    assert result["model_probability"] == pytest.approx(max(model.predict_proba(frame[features])[0]))
    assert result["base_value"] + math.fsum(x["contribution"] for x in result["contributions"]) == pytest.approx(result["model_probability"], abs=1e-5)
    assert {x["feature"] for x in result["contributions"]} == set(features)
    assert result["real_world_validated"] is False


def test_missing_road(replay):
    assert explain_road("test", 60, "missing")["status"] == "unavailable"


def test_invalid_minute(replay):
    with pytest.raises(ValueError):
        explain_road("test", 65, "road-a")
