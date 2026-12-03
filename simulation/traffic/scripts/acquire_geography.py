"""Acquire a separate OSM candidate snapshot; never overwrite baseline data."""
import argparse
import datetime
import json
import hashlib
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[3]
BASELINE = ROOT / "frontend/public/data/traffic_roads.geojson"
ENDPOINT = "https://overpass.kumi.systems/api/interpreter"
TAGS = ("name", "name:en", "name:mr", "name:hi", "official_name", "alt_name", "highway", "ref", "maxspeed", "lanes", "surface", "oneway")

def build_query(features):
    points = [p for f in features for p in f["geometry"]["coordinates"]]
    bbox = ",".join(str(x) for x in (min(p[1] for p in points), min(p[0] for p in points), max(p[1] for p in points), max(p[0] for p in points)))
    ids = sorted({int(f["properties"]["osm_way_id"]) for f in features if f["properties"].get("osm_way_id")})
    return f'[out:json][timeout:90];(way(id:{",".join(map(str, ids))});nwr["name"]["amenity"]({bbox});nwr["name"]["tourism"]({bbox}););out center;'

def compare(features, elements):
    ways = {str(e["id"]): e.get("tags", {}) for e in elements if e["type"] == "way"}
    rows = []
    for f in features:
        p = f["properties"]
        tags = ways.get(p.get("osm_way_id"))
        if not tags or not tags.get("highway"):
            continue
        rows.append({"edge_id": p["edge_id"], "osm_way_id": p["osm_way_id"], "candidate_tags": {k: tags[k] for k in TAGS if tags.get(k)}, "match_method": "exact_osm_way_id", "geometry_verified": False})
    return rows

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--contact", required=True, help="Contact email for API user agent")
    parser.add_argument("--output", type=Path, required=True, help="New directory for candidate data")
    args = parser.parse_args()
    features = json.loads(BASELINE.read_text())["features"]
    query = build_query(features)
    req = Request(ENDPOINT, data=urlencode({"data":query}).encode(), headers={"User-Agent":f"UrbanTwinAI research ({args.contact})"})
    with urlopen(req, timeout=120) as response:
        raw = response.read(20_000_001)
    if len(raw) > 20_000_000:
        raise ValueError("Response exceeds size limit")
    data = json.loads(raw)
    if data.get("remark") or not isinstance(data.get("elements"), list):
        raise ValueError("Incomplete or invalid Overpass response")
    rows = compare(features, data["elements"])
    if not rows:
        raise ValueError("No baseline road IDs matched")
    landmarks = [e for e in data["elements"] if e.get("tags", {}).get("name") and (e["tags"].get("amenity") or e["tags"].get("tourism"))]
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "osm_snapshot.json").write_bytes(raw)
    (args.output / "road_candidates.json").write_text(json.dumps(rows, ensure_ascii=False))
    (args.output / "landmarks.json").write_text(json.dumps(landmarks, ensure_ascii=False))
    (args.output / "manifest.json").write_text(json.dumps({"source":ENDPOINT,"license":"ODbL","attribution":"OpenStreetMap contributors","retrieved_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"sha256":hashlib.sha256(raw).hexdigest(),"matched_segments":len(rows),"landmarks":len(landmarks),"status":"candidate_not_validated"},indent=2))
    print(f"Matched {len(rows)} segments; {len(landmarks)} landmark records")

if __name__ == "__main__":
    main()
