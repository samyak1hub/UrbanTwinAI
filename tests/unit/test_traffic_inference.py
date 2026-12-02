import json
import math
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import pytest

from ai_engine.traffic import inference as ai


SCENARIOS = {
    "afternoon": 424,
    "early_morning": 196,
    "evening_rush": 674,
    "morning_rush": 556,
    "night": 160,
    "variable_demand": 196
}


@pytest.fixture(autouse=True)
def reset_cache():
    ai.clear_forecast_cache()
    yield
    ai.clear_forecast_cache()


def test_model_integrity():

    model, features, manifest = ai.load_model()

    assert len(features) == 56
    assert model.feature_name() == features
    assert manifest["classes"] == ai.CLASSES
    assert model.num_model_per_iteration() == 4


def test_model_status():

    status = ai.model_status()

    assert status["status"] == "ready"
    assert status["model"] == "LightGBM"
    assert status["version"] == "1.0.0"
    assert status["available_scenarios"] == 6
    assert status["replay_records"] == 603301
    assert status["prediction_horizon_minutes"] == 5
    assert status["real_world_validated"] is False


@pytest.mark.parametrize(
    "scenario,expected_roads",
    SCENARIOS.items()
)
def test_scenario_prediction(scenario, expected_roads):

    result = ai.predict_frame(scenario, 60)

    assert result["status"] == "ready"
    assert result["scenario"] == scenario
    assert result["minute"] == 60
    assert result["forecast_minute"] == 65

    assert result["observed_roads"] == expected_roads
    assert len(result["predictions"]) == expected_roads
    assert sum(result["distribution"].values()) == expected_roads

    assert result["real_time_traffic"] is False
    assert result["probabilities_calibrated"] is False


def test_morning_rush_regression():

    result = ai.predict_frame("morning_rush", 60)

    assert result["distribution"] == {
        "Free Flow": 137,
        "Moderate": 99,
        "Heavy": 91,
        "Severe": 229
    }

    assert result["worsening_roads"] == 25
    assert result["predicted_severe_roads"] == 229
    assert len(result["emerging_hotspots"]) == 4


def test_prediction_probabilities():

    result = ai.predict_frame("morning_rush", 60)

    for road in result["predictions"]:

        probabilities = road["class_probabilities"]

        assert set(probabilities) == set(ai.CLASSES)

        assert all(
            0 <= value <= 1
            for value in probabilities.values()
        )

        assert math.isclose(
            sum(probabilities.values()),
            1.0,
            abs_tol=0.0003
        )

        assert road["predicted_class"] in range(4)

        assert road["model_probability"] == (
            probabilities[road["predicted_congestion"]]
        )


def test_individual_road():

    result = ai.predict_frame(
        "morning_rush",
        60,
        "-1010142317#0"
    )

    assert result["status"] == "ready"
    assert len(result["predictions"]) == 1

    road = result["predictions"][0]

    assert road["road_id"] == "-1010142317#0"
    assert road["predicted_congestion"] == "Severe"


def test_missing_road():

    result = ai.predict_frame(
        "morning_rush",
        60,
        "nonexistent-road"
    )

    assert result["status"] == "unavailable"
    assert result["predictions"] == []


def test_invalid_scenario():

    with pytest.raises(ValueError):
        ai.predict_frame("invalid-scenario", 60)


@pytest.mark.parametrize("minute", [0, 236, 240, 241])
def test_invalid_forecast_minute(minute):

    with pytest.raises(ValueError):
        ai.predict_frame("morning_rush", minute)


@pytest.mark.parametrize("minute", [1, 235])
def test_valid_forecast_boundary(minute):

    result = ai.predict_frame("morning_rush", minute)

    assert result["forecast_minute"] == minute + 5
    assert result["status"] in {"ready", "unavailable"}


def test_cache_hit():

    cold = json.loads(
        ai.predict_frame_json("morning_rush", 60)
    )

    warm = json.loads(
        ai.predict_frame_json("morning_rush", 60)
    )

    assert cold["inference_ms"] > 0
    assert warm["inference_ms"] == 0

    cold.pop("inference_ms")
    warm.pop("inference_ms")

    assert cold == warm

    info = ai.forecast_cache_info()

    assert info["hits"] == 1
    assert info["misses"] == 1


def test_cache_mutation_protection():

    first = ai.predict_frame("morning_rush", 60)

    first["predictions"].clear()
    first["distribution"].clear()

    second = ai.predict_frame("morning_rush", 60)

    assert len(second["predictions"]) == 556
    assert sum(second["distribution"].values()) == 556


def test_cache_capacity():

    for minute in range(60, 80):
        ai.predict_frame_json("morning_rush", minute)

    info = ai.forecast_cache_info()

    assert info["maxsize"] == 16
    assert info["currsize"] == 16
    assert info["misses"] == 20

    ai.predict_frame_json("morning_rush", 60)

    assert ai.forecast_cache_info()["misses"] == 21


def test_concurrent_cache_requests():

    def request(_):
        return json.loads(
            ai.predict_frame_json("morning_rush", 60)
        )

    with ThreadPoolExecutor(max_workers=10) as pool:
        results = list(pool.map(request, range(20)))

    for result in results:
        assert result["status"] == "ready"
        assert result["observed_roads"] == 556

    info = ai.forecast_cache_info()

    assert info["misses"] == 1
    assert info["hits"] == 19


@pytest.mark.parametrize(
    "value,expected",
    [
        (None, None),
        (pd.NA, None),
        (np.nan, None),
        (np.inf, None),
        (-np.inf, None),
        (0, 0.0),
        (12.345678, 12.3457)
    ]
)
def test_safe_number(value, expected):

    assert ai.safe_number(value) == expected
