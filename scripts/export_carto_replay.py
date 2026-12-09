"""Export SUMO traffic replay to a CARTO-ready CSV, without changing source data."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COLUMNS = ("edge_id", "minute", "begin_seconds", "end_seconds", "congestion",
           "speed_kmh", "speed_ratio", "density", "occupancy", "waiting_seconds",
           "time_loss_seconds", "travel_seconds", "sampled_seconds")
CLASSES = {"smooth", "moderate", "severe", "unknown"}


def export(roads_path: Path, timeline_path: Path, output_path: Path) -> dict:
    roads = json.loads(roads_path.read_text(encoding="utf-8"))
    timeline = json.loads(timeline_path.read_text(encoding="utf-8"))
    if roads.get("type") != "FeatureCollection" or not isinstance(roads.get("features"), list):
        raise ValueError("Expected a GeoJSON FeatureCollection")
    edge_ids = [f.get("properties", {}).get("edge_id") for f in roads["features"]]
    if not all(isinstance(edge_id, str) and edge_id for edge_id in edge_ids):
        raise ValueError("Missing or invalid road edge_id")
    if len(set(edge_ids)) != len(edge_ids):
        raise ValueError("Duplicate road edge_id")
    known = set(edge_ids)
    frames = timeline.get("frames")
    if not isinstance(frames, list) or not frames:
        raise ValueError("Timeline has no frames")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    counts = Counter()
    last_end = None
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        for minute, frame in enumerate(frames):
            begin, end = float(frame["begin"]), float(frame["end"])
            if begin < 0 or end <= begin or (last_end is not None and begin < last_end):
                raise ValueError(f"Invalid or overlapping interval {minute}")
            last_end = end
            observations = frame.get("roads")
            if not isinstance(observations, dict):
                raise ValueError(f"Invalid road observations in interval {minute}")
            for edge_id, metrics in observations.items():
                if edge_id not in known:
                    raise ValueError(f"Unknown road edge: {edge_id}")
                if not isinstance(metrics, dict):
                    raise ValueError(f"Invalid metrics for {edge_id}")
                congestion = metrics.get("congestion", "unknown")
                if congestion not in CLASSES:
                    raise ValueError(f"Unknown congestion class: {congestion}")
                row = {"edge_id": edge_id, "minute": minute, "begin_seconds": begin,
                       "end_seconds": end, "congestion": congestion}
                for field in COLUMNS[5:]:
                    row[field] = metrics.get(field)
                writer.writerow(row)
                counts[congestion] += 1
    return {"frames": len(frames), "observations": sum(counts.values()),
            "road_edges": len(known), "classes": dict(counts), "output": str(output_path)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--roads", type=Path, default=ROOT / "frontend/public/data/traffic_roads.geojson")
    parser.add_argument("--timeline", type=Path, default=ROOT / "frontend/public/data/traffic_timeline.json")
    parser.add_argument("--output", type=Path, default=ROOT / "data/processed/traffic/carto_replay.csv")
    args = parser.parse_args()
    print(json.dumps(export(args.roads, args.timeline, args.output), indent=2))


if __name__ == "__main__":
    main()
