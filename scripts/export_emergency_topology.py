import json
import xml.etree.ElementTree as ET
from pathlib import Path

root = Path(__file__).resolve().parents[1]
network = ET.parse(root / "simulation/traffic/network/nagpur.net.xml").getroot()
roads = json.loads((root / "frontend/public/data/traffic_roads.geojson").read_text())
ids = {f["properties"]["edge_id"] for f in roads["features"]}
topology = {e.attrib["id"]: {"from": e.attrib["from"], "to": e.attrib["to"]}
            for e in network.findall("edge")
            if e.get("id") in ids and e.get("from") and e.get("to")}
assert set(topology) == ids, "Road geometry and SUMO topology mismatch"
path = root / "frontend/public/data/emergency/topology.json"
path.parent.mkdir(parents=True, exist_ok=True)
path.write_text(json.dumps(topology, sort_keys=True, separators=(",", ":")))
print("Exported junction topology for", len(topology), "directed edges")
