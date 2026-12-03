"""Inventory mapped waterways from the existing OSM snapshot."""
import argparse
import json
from collections import Counter
from pathlib import Path
from xml.etree.ElementTree import iterparse

def audit(path):
    nodes = {}
    features = []
    counts = Counter()
    for _, element in iterparse(path, events=("end",)):
        if element.tag == "node":
            nodes[element.attrib["id"]] = [float(element.attrib["lon"]), float(element.attrib["lat"])]
            element.clear()
        elif element.tag == "way":
            tags = {t.attrib["k"]: t.attrib["v"] for t in element.findall("tag")}
            kind = tags.get("waterway")
            if kind in {"river", "stream", "canal", "drain", "ditch"}:
                refs = [n.attrib["ref"] for n in element.findall("nd")]
                counts[kind] += 1
                if len(refs) >= 2 and all(n in nodes for n in refs):
                    features.append({"type":"Feature","geometry":{"type":"LineString","coordinates":[nodes[n] for n in refs]},"properties":{"osm_way_id":element.attrib["id"],"waterway":kind,"name":tags.get("name"),"source":"OSM snapshot"}})
            element.clear()
    report = {"mapped_way_counts":dict(counts),"complete_geometry_count":len(features),"incomplete_geometry_count":sum(counts.values())-len(features),"drainage_capacity_known":False,"coverage_validated":False,"limitations":"Mapped surface waterways are not a complete stormwater drainage inventory; absence does not imply no drainage."}
    return {"type":"FeatureCollection","features":features}, report

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default="simulation/traffic/network/nagpur.osm")
    parser.add_argument("--output", default="flood-audit")
    args = parser.parse_args()
    geometry, report = audit(args.source)
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    (out/"waterways.geojson").write_text(json.dumps(geometry))
    (out/"coverage.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
