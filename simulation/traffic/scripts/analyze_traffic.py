import json
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "simulation/traffic/results"
OUTPUT = ROOT / "frontend/public/data/traffic_analytics.json"

scenarios = {
    "low": "Low demand",
    "moderate": "Moderate demand",
    "baseline": "High demand"
}

analytics = []

for scenario, label in scenarios.items():

    root = ET.parse(
        RESULTS / f"{scenario}_statistics.xml"
    ).getroot()

    v = root.find("vehicles").attrib
    t = root.find("teleports").attrib
    s = root.find("vehicleTripStatistics").attrib
    p = root.find("performance").attrib

    loaded = int(v["loaded"])
    inserted = int(v["inserted"])
    running = int(v["running"])
    waiting = int(v["waiting"])
    teleports = int(t["total"])

    analytics.append({
        "id": scenario,
        "name": label,
        "scheduled_vehicles": loaded,
        "inserted_vehicles": inserted,
        "running_vehicles": running,
        "waiting_for_insertion": waiting,
        "teleport_events": teleports,
        "jam_teleports": int(t["jam"]),
        "yield_teleports": int(t["yield"]),
        "average_speed_kmh": round(
            float(s["speed"]) * 3.6, 2
        ),
        "average_waiting_seconds": float(
            s["waitingTime"]
        ),
        "average_time_loss_seconds": float(
            s["timeLoss"]
        ),
        "average_duration_seconds": float(
            s["duration"]
        ),
        "average_route_length_m": float(
            s["routeLength"]
        ),
        "simulation_duration_seconds": float(
            p["duration"]
        ),
        "execution_time_seconds": float(
            p["clockDuration"]
        ),
        "real_time_factor": float(
            p["realTimeFactor"]
        ),
        "insertion_rate_percent": round(
            inserted / loaded * 100, 2
        )
    })

report = {
    "city": "Nagpur",
    "engine": "Eclipse SUMO 1.28.0",
    "data_type": "Synthetic traffic simulation",
    "random_seed": 42,
    "road_edges": 2811,
    "junctions": 1307,
    "traffic_signal_controllers": 25,
    "limitations": [
        "Synthetic vehicle demand, not live traffic",
        "Limited central Nagpur study area",
        "Traffic signal settings are not calibrated",
        "Trip averages include unfinished journeys",
        "Teleport events affect simulation realism"
    ],
    "scenarios": analytics
}

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

OUTPUT.write_text(
    json.dumps(report, indent=2),
    encoding="utf-8"
)

print("URBANTWIN AI - TRAFFIC ANALYTICS")
print("=" * 45)

for item in analytics:
    print(
        item["name"],
        "| Speed:", item["average_speed_kmh"],
        "| Teleports:", item["teleport_events"]
    )

print("\nAnalytics exported successfully")
print("Output:", OUTPUT)
