"""Audit synthetic reference speeds without modifying the network or model."""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

def audit(features):
    classes = Counter()
    high = Counter()
    tagged = 0
    for feature in features:
        p = feature["properties"]
        category = p.get("osm_highway", "unknown")
        classes[category] += 1
        if p["speed_limit_kmh"] >= 80:
            high[category] += 1
        tagged += bool(p.get("osm_maxspeed"))
    return {"segments": sum(classes.values()), "osm_speed_tagged": tagged,
            "reference_at_least_80_kmh": sum(high.values()),
            "by_class": {k: {"segments": v, "reference_at_least_80_kmh": high[k]} for k,v in sorted(classes.items())},
            "note": "80 km/h is an audit threshold, not a legal speed limit. SUMO speeds are synthetic."}

if __name__ == "__main__":
    data = json.loads((ROOT / "frontend/public/data/traffic_roads.geojson").read_text())
    print(json.dumps(audit(data["features"]), indent=2))
