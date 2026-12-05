import pytest
from ai_engine.flood.mobility import couple
from ai_engine.agentic.cascade import simulate_cascade


def test_matched_road_speed_and_missing_data():
    roads = couple(
        [{"road_id": "a", "speed_kmh": 40},
         {"road_id": "b", "speed_kmh": 60},
         {"road_id": "c", "speed_kmh": None}],
        {"a": 80, "c": 50}, .5)
    assert roads[0]["baseline_speed_kmh"] == 40
    assert roads[0]["scenario_speed_kmh"] == pytest.approx(24)
    assert roads[0]["status"] == "available"
    assert all(r["status"] == "unavailable" and r["scenario_speed_kmh"] is None
               for r in roads[1:])


@pytest.mark.parametrize("reduction", [-.1, .91, float("nan"), float("inf")])
def test_invalid_reduction(reduction):
    with pytest.raises(ValueError):
        couple([], {}, reduction)


@pytest.mark.parametrize("score,reduction,expected", [(0,.9,40),(100,0,40),(100,.9,4)])
def test_speed_boundary(score, reduction, expected):
    assert couple([{"road_id":"a","speed_kmh":40}], {"a":score}, reduction)[0]["scenario_speed_kmh"] == pytest.approx(expected)


def test_cascade_propagation():
    result = simulate_cascade("flood", .8, .5)
    assert result["scores"]["flood"] == pytest.approx(.8)
    assert result["scores"]["traffic"] == pytest.approx(.4)
    assert result["scores"]["emergency"] == pytest.approx(.2)
    assert result["scores"]["environment"] == pytest.approx(.2)
    assert result["scores"]["energy"] == pytest.approx(.4)
    assert result["real_world_validated"] is False


def test_zero_transfer():
    result = simulate_cascade("flood", .8, 0)
    assert result["paths"] == []
    assert all(v == 0 for k,v in result["scores"].items() if k != "flood")


@pytest.mark.parametrize("origin,stress,transfer", [("unknown",.5,.5),("flood",-1,.5),("flood",.5,1.1),("flood",float("nan"),.5)])
def test_invalid_cascade(origin, stress, transfer):
    with pytest.raises(ValueError):
        simulate_cascade(origin, stress, transfer)
