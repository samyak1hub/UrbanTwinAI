"""Validate candidate metadata without changing the production dataset."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

def main():
    folder = Path(sys.argv[1])
    baseline = json.loads((ROOT / "frontend/public/data/traffic_roads.geojson").read_text())["features"]
    roads = {f["properties"]["edge_id"]: f["properties"] for f in baseline}
    candidates = json.loads((folder / "road_candidates.json").read_text())
    landmarks = json.loads((folder / "landmarks.json").read_text())
    seen = set()
    new_names = changed_names = speed_tags = 0
    for row in candidates:
        edge = row["edge_id"]
        if edge in seen or edge not in roads or str(row["osm_way_id"]) != str(roads[edge]["osm_way_id"]):
            raise ValueError("Duplicate or mismatched road ID")
        seen.add(edge)
        tags = row["candidate_tags"]
        name = tags.get("name")
        old = roads[edge].get("name")
        new_names += bool(name and old in (None, "", "Unnamed road"))
        changed_names += bool(name and old not in (None, "", "Unnamed road", name))
        speed_tags += bool(tags.get("maxspeed"))
    valid_landmarks = [e for e in landmarks if 21.130595 <= e["lat"] <= 21.164306 and 79.049196 <= e["lon"] <= 79.114818 and e["tags"].get("name")]
    report = {"matched_segments":len(seen),"baseline_segments":len(roads),"new_names":new_names,"changed_names":changed_names,"candidate_speed_tags":speed_tags,"in_bounds_landmarks":len(valid_landmarks),"excluded_landmarks":len(landmarks)-len(valid_landmarks),"geometry_verified":False,"status":"metadata_checks_only"}
    (folder / "validation.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))

if __name__ == "__main__":
    main()
