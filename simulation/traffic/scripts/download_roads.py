from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlencode
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "network" / "nagpur.osm"

query = """
[out:xml][timeout:120];
way["highway"](21.135,79.075,21.155,79.100);
(._;>;);
out body;
"""

request = Request(
    "https://overpass-api.de/api/interpreter",
    data=urlencode({"data": query}).encode(),
    headers={"User-Agent": "UrbanTwinAI/0.4 Research Project"}
)

print("Downloading Nagpur road network...")

with urlopen(request, timeout=180) as response:
    data = response.read()

root = ET.fromstring(data)

nodes = root.findall("node")
ways = root.findall("way")

if not nodes or not ways:
    raise RuntimeError("Road dataset is empty")

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_bytes(data)

print("\nROAD NETWORK DOWNLOAD COMPLETE")
print("=" * 40)
print("OSM nodes:", len(nodes))
print("OSM ways:", len(ways))
print("File size:", round(len(data) / 1024, 2), "KB")
print("Saved to:", OUTPUT)
