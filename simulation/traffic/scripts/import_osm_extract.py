"""Import a bounded OSM XML extract without altering baseline."""
import argparse
import hashlib
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from acquire_geography import BASELINE, compare

def main():
    p = argparse.ArgumentParser()
    p.add_argument("extract", type=Path)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--source", required=True)
    a = p.parse_args()
    features = json.loads(BASELINE.read_text())["features"]
    ids = {str(f["properties"]["osm_way_id"]) for f in features}
    elements = []
    for _, e in ET.iterparse(a.extract, events=("end",)):
        if e.tag not in ("node", "way", "relation"):
            continue
        tags = {t.attrib["k"]:t.attrib["v"] for t in e.findall("tag")}
        if e.tag == "way" and e.get("id") in ids:
            elements.append({"type":"way","id":int(e.get("id")),"tags":tags})
        elif e.tag == "node" and tags.get("name") and (tags.get("amenity") or tags.get("tourism")):
            elements.append({"type":"node","id":int(e.get("id")),"lat":float(e.get("lat")),"lon":float(e.get("lon")),"tags":tags})
        e.clear()
    rows = compare(features,elements)
    if not rows:
        raise ValueError("No matching baseline ways")
    landmarks = [e for e in elements if e["type"]=="node"]
    a.output.mkdir(parents=True,exist_ok=False)
    for name,data in {"road_candidates":rows,"landmarks":landmarks,"manifest":{"source":a.source,"sha256":hashlib.file_digest(a.extract.open("rb"),"sha256").hexdigest(),"license":"ODbL 1.0","attribution":"OpenStreetMap contributors","matched_segments":len(rows),"landmarks":len(landmarks),"status":"candidate_not_validated"}}.items():
        (a.output / (name+".json")).write_text(json.dumps(data,ensure_ascii=False,indent=2))
    print((a.output / "manifest.json").read_text())

if __name__ == "__main__":
    main()
