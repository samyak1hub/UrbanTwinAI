import pytest
from ai_engine.flood.response import compare_dispatch

def test_dispatch_rank_changes():
    graph={"a":{"d"},"b":{"d"},"c":set(),"d":set()}
    costs={"a":2,"b":3,"c":1,"d":1}
    scores={"a":100,"b":0,"c":0,"d":0}
    result=compare_dispatch(graph,costs,scores,["a","b","c","a"],"d",.5)
    assert result["baseline_order"]==["a","b"]
    assert result["scenario_order"]==["b","a"]
    assert len(result["candidates"])==3
    assert result["candidates"][2]["status"]=="unreachable"
    assert result["real_world_validated"] is False
    dry=compare_dispatch(graph,costs,scores,["a","b","c"],"d",0)
    assert dry["baseline_order"]==dry["scenario_order"]
    assert all(c["baseline"]==c["scenario"] for c in dry["candidates"])

def test_dispatch_invalid():
    graph={"a":set()}
    costs={"a":1}
    scores={"a":0}
    for origins in ([],["unknown"],[str(i) for i in range(11)]):
        with pytest.raises(ValueError):
            compare_dispatch(graph,costs,scores,origins,"a")
    with pytest.raises(ValueError):
        compare_dispatch(graph,costs,scores,["a"],"unknown")
    with pytest.raises(ValueError):
        compare_dispatch(graph,costs,scores,["a"],"a",1)

def test_dispatch_all_unreachable():
    result=compare_dispatch({"a":set(),"b":set()},{"a":1,"b":1},{"a":0,"b":0},["a"],"b")
    assert result["baseline_order"]==result["scenario_order"]==[]
    assert result["candidates"][0]["scenario"] is None
