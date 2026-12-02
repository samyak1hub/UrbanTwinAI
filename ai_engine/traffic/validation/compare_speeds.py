from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]

DATA = ROOT / "data/processed/traffic"
EXTERNAL = ROOT / "data/external/traffic"

matches = pd.read_csv(
    EXTERNAL / "spatial_matches.csv",
    dtype={"road_id": str}
)

columns = [
    "scenario",
    "seed",
    "road_id",
    "minute",
    "speed_kmh",
    "sampledSeconds"
]

traffic = pd.read_csv(
    DATA / "traffic_dataset_full.csv",
    usecols=columns,
    dtype={"road_id": str}
)

traffic = traffic[
    (traffic["seed"] == 2026)
    & (traffic["sampledSeconds"] > 0)
    & (traffic["speed_kmh"] >= 0)
    & traffic["road_id"].isin(matches["road_id"])
].copy()

traffic = traffic.dropna(
    subset=["speed_kmh", "sampledSeconds"]
)

print("=" * 75)
print("URBANTWINAI - EXTERNAL SPEED BENCHMARK")
print("=" * 75)

print("Independent simulation seed: 2026")
print("Matching simulation records:", len(traffic))

results = []

for location, candidates in matches.groupby("location"):

    observed = candidates[
        "observed_speed_kmh"
    ].iloc[0]

    print(f"\nLOCATION: {location}")
    print(f"Observed car speed: {observed:.2f} km/h")

    for radius in [10, 25, 50]:

        nearby = candidates[
            candidates["distance_m"] <= radius
        ]

        subset = traffic[
            traffic["road_id"].isin(nearby["road_id"])
        ]

        for scenario, group in subset.groupby("scenario"):

            simulated = np.average(
                group["speed_kmh"],
                weights=group["sampledSeconds"]
            )

            difference = simulated - observed

            results.append({
                "location": location,
                "radius_m": radius,
                "scenario": scenario,
                "observed_car_speed_kmh": observed,
                "simulated_speed_kmh": round(simulated, 3),
                "difference_kmh": round(difference, 3),
                "absolute_difference_kmh":
                    round(abs(difference), 3),
                "percentage_difference":
                    round(100 * difference / observed, 3),
                "candidate_roads": len(nearby),
                "observed_simulation_roads":
                    group["road_id"].nunique(),
                "simulation_records": len(group)
            })

            print(
                f"{radius:2}m | "
                f"{scenario:18} | "
                f"Simulated: {simulated:6.2f} km/h | "
                f"Difference: {difference:+6.2f}"
            )

if not results:
    raise SystemExit("No comparable simulation records.")

benchmark = pd.DataFrame(results)

benchmark.to_csv(
    EXTERNAL / "speed_benchmark.csv",
    index=False
)

print("\n===== DESCRIPTIVE BENCHMARK METRICS =====")

for radius, group in benchmark.groupby("radius_m"):

    errors = group["difference_kmh"]

    mae = np.mean(np.abs(errors))
    rmse = np.sqrt(np.mean(errors ** 2))

    print(f"\nMatching radius: {radius} metres")
    print("Comparison records:", len(group))
    print("Unique locations:", group.location.nunique())
    print(f"MAE: {mae:.3f} km/h")
    print(f"RMSE: {rmse:.3f} km/h")
    print(f"Mean bias: {errors.mean():+.3f} km/h")

print("\nOutput:", EXTERNAL / "speed_benchmark.csv")
print("EXTERNAL SPEED BENCHMARK COMPLETE")
print("Real-world forecasting validated: NO")
