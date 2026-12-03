from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def test_flood_status():
    response = client.get("/api/v1/flood/status")
    assert response.status_code == 200
    data = response.json()
    assert data["roads"] == 2811
    assert data["available"] == 2810
    assert data["real_world_validated"] is False

def test_flood_scenario():
    response = client.get("/api/v1/flood/scenario")
    assert response.status_code == 200
    data = response.json()
    assert data["water_balance"]["residual_runoff_mm"] == 60
    assert len(data["roads"]) == 2811
    assert len({r["road_id"] for r in data["roads"]}) == 2811
    assert sum(r["score"] is None for r in data["roads"]) == 1
    assert all(0 <= r["score"] <= 100 for r in data["roads"] if r["score"] is not None)

def test_flood_dry_scenario():
    response = client.get("/api/v1/flood/scenario", params={"intensity_mm_h":0})
    assert response.status_code == 200
    assert all(r["score"] in (0,None) for r in response.json()["roads"])

def test_flood_invalid_parameters():
    for params in ({"intensity_mm_h":301},{"duration_minutes":0},{"runoff_coefficient":1.1},{"drainage_mm_h":-1}):
        assert client.get("/api/v1/flood/scenario",params=params).status_code == 422


def test_routing_api():
    from backend.app.routers.flood import routing_graph
    response=client.get("/api/v1/flood/routing/endpoints")
    assert response.status_code==200
    ids=response.json()["road_ids"]
    assert len(ids)==2314 and len(set(ids))==2314
    graph,_=routing_graph()
    eligible=set(ids)
    a,b=next((a,b) for a in ids for b in sorted(graph[a]) if b in eligible and a!=b)
    params={"start":a,"end":b}
    dry=client.get("/api/v1/flood/routing",params={**params,"intensity_mm_h":0})
    wet=client.get("/api/v1/flood/routing",params={**params,"intensity_mm_h":100})
    assert dry.status_code==wet.status_code==200
    d,w=dry.json(),wet.json()
    assert d["baseline"]==d["scenario"]==w["baseline"]
    assert w["scenario"]["cost_seconds"]>=w["baseline"]["cost_seconds"]-1e-8
    assert w["real_world_validated"] is False
    for route in (w["baseline"],w["scenario"]):
        assert route["edges"][0]==a and route["edges"][-1]==b
        assert all(y in graph[x] for x,y in zip(route["edges"],route["edges"][1:]))
    assert client.get("/api/v1/flood/routing",params={**params,"start":"invalid-road"}).status_code==400
    assert client.get("/api/v1/flood/routing",params={**params,"maximum_speed_reduction":1}).status_code==422
    assert client.get("/api/v1/flood/routing").status_code==422


def test_response_api():
    ids=client.get("/api/v1/flood/routing/endpoints").json()["road_ids"]
    params={"origins":[ids[0],ids[1]],"destination":ids[0],"intensity_mm_h":0}
    r=client.get("/api/v1/flood/response",params=params)
    assert r.status_code==200
    d=r.json()
    assert d["baseline_order"]==d["scenario_order"]
    assert len(d["candidates"])==2
    assert d["real_world_validated"] is False
    assert all(c["baseline"]==c["scenario"] for c in d["candidates"])
    assert client.get("/api/v1/flood/response",params={**params,"origins":["invalid"]}).status_code==400
    assert client.get("/api/v1/flood/response",params={**params,"origins":ids[:11]}).status_code==422
