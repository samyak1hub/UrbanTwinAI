"""Experimental speed caps, not observed or legal speed limits."""
import argparse
import json
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter

CAPS = {"trunk":60,"primary":50,"secondary":40,"tertiary":40,"residential":30,"service":20,"living_street":15,"unclassified":30,"track":20,"trunk_link":40,"primary_link":40,"secondary_link":30,"tertiary_link":30}
def target(p):
    tag = str(p.get("osm_maxspeed","")).strip()
    if re.fullmatch(r"[0-9]+(?:\.[0-9]+)?(?: km/h)?",tag):
        value=float(tag.split()[0])
        if 0 < value <= 150:
            return value,"osm_numeric_tag"
    return CAPS.get(p.get("osm_highway")),"experimental_class_cap"

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    roads=json.loads(Path("frontend/public/data/traffic_roads.geojson").read_text())["features"]
    by_id={f["properties"]["edge_id"]:f["properties"] for f in roads}
    tree=ET.parse("simulation/traffic/network/nagpur.net.xml")
    counts=Counter()
    changes=[]
    for edge in tree.getroot().findall("edge"):
        eid=edge.get("id")
        if eid not in by_id or edge.get("function")=="internal":
            continue
        cap,source=target(by_id[eid])
        if cap is None:
            counts["unclassified_unchanged"]+=1
            continue
        for lane in edge.findall("lane"):
            old=float(lane.attrib["speed"])
            new=min(old,cap/3.6)
            if new < old-1e-6:
                lane.set("speed",f"{new:.6f}")
                changes.append(dict(edge_id=eid,lane_id=lane.get("id"),old_kmh=round(old*3.6,3),new_kmh=round(new*3.6,3),source=source))
                counts[source]+=1
    assert changes and all(0<c["new_kmh"]<=c["old_kmh"] for c in changes)
    tree.write(args.output/"nagpur.calibrated.net.xml",encoding="utf-8",xml_declaration=True)
    report=dict(changed_lanes=len(changes),changed_edges=len({c["edge_id"] for c in changes}),counts=dict(counts),class_caps_kmh=CAPS,limitations="Experimental caps only; no measured traffic calibration. Internal connectors unchanged. No speed increases or access changes.")
    (args.output/"report.json").write_text(json.dumps(report,indent=2))
    (args.output/"changes.json").write_text(json.dumps(changes))
    print(json.dumps(report,indent=2))
if __name__=="__main__":
    main()
