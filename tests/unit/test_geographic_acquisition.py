from simulation.traffic.scripts.acquire_geography import build_query, compare

def test_candidates():
    features = [{"geometry":{"coordinates":[[79,21],[79.1,21.1]]},"properties":{"edge_id":"123#0","osm_way_id":"123"}}]
    assert "way(id:123)" in build_query(features)
    rows = compare(features,[{"type":"way","id":123,"tags":{"highway":"secondary","name":"Example"}},{"type":"node","id":123,"tags":{"name":"Wrong"}}])
    assert len(rows) == 1
    assert rows[0]["candidate_tags"]["name"] == "Example"
    assert rows[0]["geometry_verified"] is False
    assert "name" not in features[0]["properties"]
