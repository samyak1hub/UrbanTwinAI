import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path
import sumolib

ROOT = Path(__file__).resolve().parents[3]

NETWORK = ROOT / "simulation/traffic/network/nagpur.net.xml"
METRICS = ROOT / "simulation/traffic/results/edge_metrics.xml"
OUTPUT = ROOT / "frontend/public/data"

OUTPUT.mkdir(parents=True, exist_ok=True)

net = sumolib.net.readNet(str(NETWORK))

features = []
edge_ids = set()

for edge in net.getEdges():
    edge_id = edge.getID()
    coordinates = []

    for x, y in edge.getShape():
        lon, lat = net.convertXY2LonLat(x, y)
        coordinates.append([
            round(lon, 6),
            round(lat, 6)
        ])

    if len(coordinates) < 2:
        continue

    features.append({
        "type": "Feature",
        "id": edge_id,
        "geometry": {
            "type": "LineString",
            "coordinates": coordinates
        },
        "properties": {
            "edge_id": edge_id,
            "name": edge.getName() or "Unnamed road",
            "length_m": round(edge.getLength(), 2),
            "speed_limit_kmh": round(
                edge.getSpeed() * 3.6, 2
            ),
            "lanes": edge.getLaneNumber(),
            "passenger_access": edge.allows("passenger")
        }
    })

    edge_ids.add(edge_id)

geometry_path = OUTPUT / "traffic_roads.geojson"

geometry_path.write_text(
    json.dumps({
        "type": "FeatureCollection",
        "features": features
    }, separators=(",", ":")),
    encoding="utf-8"
)

def number(element, key, multiplier=1):
    try:
        value = float(element.attrib[key]) * multiplier
        return round(value, 2) if math.isfinite(value) else None
    except (KeyError, ValueError):
        return None

root = ET.parse(METRICS).getroot()

frames = []
observations = 0
unmatched = 0

for interval in root.findall("interval"):
    roads = {}

    for edge in interval.findall("edge"):
        edge_id = edge.get("id")

        if edge_id not in edge_ids:
            unmatched += 1
            continue

        sampled = number(edge, "sampledSeconds")
        ratio = number(edge, "speedRelative")

        if sampled is None or sampled <= 0:
            continue

        if ratio is None or ratio < 0:
            congestion = "unknown"
        elif ratio >= 0.75:
            congestion = "smooth"
        elif ratio >= 0.40:
            congestion = "moderate"
        else:
            congestion = "severe"

        roads[edge_id] = {
            "speed_kmh": number(edge, "speed", 3.6),
            "speed_ratio": ratio,
            "density": number(edge, "density"),
            "occupancy": number(edge, "occupancy"),
            "waiting_seconds": number(edge, "waitingTime"),
            "time_loss_seconds": number(edge, "timeLoss"),
            "travel_seconds": number(edge, "traveltime"),
            "sampled_seconds": sampled,
            "congestion": congestion
        }

        observations += 1

    frames.append({
        "begin": float(interval.get("begin")),
        "end": float(interval.get("end")),
        "roads": roads
    })

report = {
    "city": "Nagpur",
    "scenario": "baseline",
    "data_type": "Synthetic SUMO simulation",
    "interval_seconds": 60,
    "duration_seconds": 3600,
    "total_road_edges": len(features),
    "total_observations": observations,
    "unmatched_observations": unmatched,
    "congestion_method": "Relative speed thresholds",
    "frames": frames
}

metrics_path = OUTPUT / "traffic_timeline.json"

metrics_path.write_text(
    json.dumps(report, separators=(",", ":")),
    encoding="utf-8"
)

print("URBANTWIN AI - GEOSPATIAL ENGINE")
print("=" * 45)
print("Road geometries:", len(features))
print("Timeline frames:", len(frames))
print("Traffic observations:", observations)
print("Unmatched observations:", unmatched)

for path in [geometry_path, metrics_path]:
    print(
        path.name,
        "|",
        round(path.stat().st_size / 1024, 2),
        "KB"
    )

if features:
    print("\nSample road geometry:")
    print(json.dumps(features[0], indent=2))

print("\nGeospatial export completed.")
