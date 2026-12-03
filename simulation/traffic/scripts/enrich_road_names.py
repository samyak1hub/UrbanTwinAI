"""Recover names from exact OSM way IDs without changing road identity."""
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

def enrich(data, osm_root):
    names = {}
    for way in osm_root.findall("way"):
        tags = {tag.get("k"): tag.get("v") for tag in way.findall("tag")}
        if tags.get("highway") and tags.get("name"):
            names[way.get("id")] = tags["name"]
    for feature in data["features"]:
        props = feature["properties"]
        match = re.fullmatch(r"-?(\d+)(?:#\d+)?", props["edge_id"])
        if props.get("name_source") == "osm_way_name":
            continue
        if props.get("name") and props["name"] != "Unnamed road":
            props["name_source"] = "existing_sumo"
        elif match and match[1] in names:
            props.update(name=names[match[1]], name_source="osm_way_name", osm_way_id=match[1])
        else:
            props["name_source"] = "unknown"
    return data

if __name__ == "__main__":
    path = ROOT / "frontend/public/data/traffic_roads.geojson"
    data = enrich(json.loads(path.read_text(encoding="utf-8")), ET.parse(ROOT / "simulation/traffic/network/nagpur.osm").getroot())
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("Named segments:", sum(f["properties"]["name_source"] != "unknown" for f in data["features"]))
