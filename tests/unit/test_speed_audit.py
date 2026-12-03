from simulation.traffic.scripts.audit_road_speeds import audit

def test_audit():
    features = [{"properties":{"osm_highway":"secondary","speed_limit_kmh":100}},
                {"properties":{"osm_highway":"residential","speed_limit_kmh":30,"osm_maxspeed":"30"}}]
    result = audit(features)
    assert result["segments"] == 2
    assert result["osm_speed_tagged"] == 1
    assert result["reference_at_least_80_kmh"] == 1
    assert result["by_class"]["secondary"]["reference_at_least_80_kmh"] == 1
    assert features[0]["properties"]["speed_limit_kmh"] == 100
