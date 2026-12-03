import pytest
from ai_engine.flood.routing import load_graph, shortest_path, compare_routes

def test_alternative():
    graph={"a":{"b","c"},"b":{"d"},"c":{"d"},"d":set()}
    costs={"a":1,"b":2,"c":3,"d":1}
    scores={"a":0,"b":100,"c":0,"d":0}
    result=compare_routes(graph,costs,scores,"a","d",.5)
    assert result["baseline"]["edges"]==["a","b","d"]
    assert result["scenario"]["edges"]==["a","c","d"]
    assert result["scenario"]["cost_seconds"]>=result["baseline"]["cost_seconds"]
    assert shortest_path(graph,costs,"d","a") is None
    assert compare_routes(graph,costs,scores,"a","d",0)["baseline"]==compare_routes(graph,costs,scores,"a","d",0)["scenario"]
    scores["b"]=None
    assert compare_routes(graph,costs,scores,"a","d")["baseline"]["edges"]==["a","c","d"]
    with pytest.raises(ValueError):
        compare_routes(graph,costs,scores,"b","d")

def test_lane_permissions(tmp_path):
    p=tmp_path/"network.xml"
    p.write_text("""<net>
    <edge id="a"><lane index="0" speed="10" length="100" allow="bus"/><lane index="1" speed="10" length="100"/></edge>
    <edge id="b"><lane index="0" speed="10" length="100"/></edge>
    <edge id="c"><lane index="0" speed="10" length="100" disallow="passenger"/></edge>
    <edge id="d"><lane index="0" speed="10" length="100"/></edge>
    <connection from="a" to="b" fromLane="0" toLane="0"/>
    <connection from="a" to="d" fromLane="1" toLane="0"/>
    </net>""")
    graph,costs=load_graph(p)
    assert set(costs)=={"a","b","d"}
    assert graph["a"]=={"d"}
    assert shortest_path(graph,costs,"a","b") is None
    assert shortest_path(graph,costs,"a","d")["cost_seconds"]==20
