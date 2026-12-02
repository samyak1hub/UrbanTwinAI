from pathlib import Path
import defusedxml.ElementTree as ET
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[2]

INPUT = ROOT / "simulation/traffic/results/edge_metrics.xml"
OUTPUT = ROOT / "data/processed/traffic/traffic_dataset.csv"

FEATURES = [
    "sampledSeconds",
    "traveltime",
    "density",
    "laneDensity",
    "occupancy",
    "waitingTime",
    "timeLoss",
    "speed",
    "speedRelative",
    "departed",
    "arrived",
    "entered",
    "left",
    "flow",
    "distance"
]


def preprocess():
    print("UrbanTwinAI Traffic Preprocessing")
    print("=" * 45)

    root = ET.parse(INPUT).getroot()
    records = []

    for interval in root.findall("interval"):
        begin = float(interval.get("begin"))
        end = float(interval.get("end"))

        for edge in interval.findall("edge"):
            record = {
                "scenario": "baseline",
                "road_id": edge.get("id"),
                "time_seconds": end,
                "minute": int(end / 60)
            }

            for feature in FEATURES:
                record[feature] = edge.get(feature)

            records.append(record)

    df = pd.DataFrame(records)

    for feature in FEATURES:
        df[feature] = pd.to_numeric(
            df[feature], errors="coerce"
        )

    df = df.replace([np.inf, -np.inf], np.nan)

    df = df.drop_duplicates(
        subset=["scenario", "road_id", "time_seconds"]
    )

    df = df.dropna(
        subset=["road_id", "speed", "speedRelative"]
    )

    df = df[
        (df["speed"] >= 0) &
        (df["speedRelative"] >= 0)
    ].copy()

    df["speed_kmh"] = df["speed"] * 3.6

    df["congestion_score"] = (
        1 - df["speedRelative"].clip(0, 1)
    ) * 100

    df["congestion_level"] = pd.cut(
        df["congestion_score"],
        bins=[-0.01, 20, 40, 70, 100],
        labels=["Free Flow", "Moderate", "Heavy", "Severe"],
        include_lowest=True
    )

    df = df.sort_values(
        ["scenario", "road_id", "time_seconds"]
    )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT, index=False)

    print("Processed records:", len(df))
    print("Unique roads:", df["road_id"].nunique())
    print("Time intervals:", df["minute"].nunique())
    print("Dataset columns:", len(df.columns))
    print("Average speed:", round(df["speed_kmh"].mean(), 2), "km/h")
    print("Average congestion:", round(df["congestion_score"].mean(), 2))

    print("\nCongestion distribution:")
    print(df["congestion_level"].value_counts())

    print("\nMissing values:")
    print(df.isna().sum())

    print("\nDataset saved to:", OUTPUT)
    print("\nPreprocessing completed successfully.")


if __name__ == "__main__":
    preprocess()
