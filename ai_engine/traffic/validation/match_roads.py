import json
from pathlib import Path

import pandas as pd
from shapely.geometry import Point, shape
from shapely import transform
from pyproj import Transformer

ROOT = Path(__file__).resolve().parents[3]

ROAD_FILE = (
    ROOT / "frontend/public/data/traffic_roads.geojson"
)

OBSERVED_FILE = (
    ROOT / "data/external/traffic/observed_car_speeds.csv"
)

OUTPUT_FILE = (
    ROOT / "data/external/traffic/spatial_matches.csv"
)

MAX_DISTANCE = 50

project = Transformer.from_crs(
    "EPSG:4326",
    "EPSG:32644",
    always_xy=True
).transform

network = json.loads(ROAD_FILE.read_text())
observed = pd.read_csv(OBSERVED_FILE)

roads = []

for feature in network["features"]:
    props = feature["properties"]

    if not props.get("passenger_access", False):
        continue

    geometry = transform(
        shape(feature["geometry"]),
        project,
        interleaved=False
    )

    roads.append({
        "road_id": props["edge_id"],
        "road_name": props.get("name", "Unnamed road"),
        "speed_limit_kmh": props.get("speed_limit_kmh"),
        "geometry": geometry
    })

results = []

print("=" * 70)
print("URBANTWINAI - SPATIAL ROAD MATCHING")
print("=" * 70)

for row in observed.itertuples(index=False):

    point = transform(
        Point(row.longitude, row.latitude),
        project,
        interleaved=False
    )

    candidates = []

    for road in roads:
        distance = point.distance(road["geometry"])

        if distance <= MAX_DISTANCE:
            candidates.append((distance, road))

    candidates.sort(key=lambda item: item[0])

    if not candidates:
        print(f"UNMATCHED | {row.location}")
        continue

    print(
        f"MATCHED | {row.location} | "
        f"{len(candidates)} candidate roads | "
        f"Nearest: {candidates[0][0]:.2f} m"
    )

    for rank, (distance, road) in enumerate(
        candidates, start=1
    ):
        results.append({
            "location": row.location,
            "latitude": row.latitude,
            "longitude": row.longitude,
            "observed_speed_kmh":
                row.observed_mean_car_speed_kmh,
            "road_id": road["road_id"],
            "road_name": road["road_name"],
            "speed_limit_kmh": road["speed_limit_kmh"],
            "distance_m": round(distance, 2),
            "candidate_rank": rank,
            "source_pdf_page": row.source_pdf_page
        })

if not results:
    raise SystemExit("No candidate roads found.")

matches = pd.DataFrame(results)
matches.to_csv(OUTPUT_FILE, index=False)

print("\n===== MATCHING SUMMARY =====")
print("Passenger-access roads:", len(roads))
print("Survey locations:", len(observed))
print("Matched locations:", matches.location.nunique())
print("Unmatched locations:",
      len(observed) - matches.location.nunique())
print("Candidate road matches:", len(matches))
print("Maximum matching distance:", MAX_DISTANCE, "m")
print("Output:", OUTPUT_FILE)

print("\n===== NEAREST ROAD CANDIDATES =====")
print(
    matches[matches.candidate_rank == 1][[
        "location",
        "road_id",
        "road_name",
        "distance_m",
        "observed_speed_kmh",
        "speed_limit_kmh"
    ]].to_string(index=False)
)

print("\nSPATIAL MATCHING COMPLETE")
