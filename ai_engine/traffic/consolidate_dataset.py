from pathlib import Path
import defusedxml.ElementTree as ET
import pandas as pd
import numpy as np
import json

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw/traffic"
OUTPUT = ROOT / "data/processed/traffic/traffic_dataset_full.csv"
TEMP = OUTPUT.with_suffix(".tmp")

FEATURES = [
    "sampledSeconds", "traveltime", "density",
    "laneDensity", "occupancy", "waitingTime",
    "timeLoss", "speed", "speedRelative",
    "departed", "arrived", "entered", "left",
    "flow", "distance"
]

def main():
    folders = sorted(RAW.glob("*/edge_metrics.xml"))
    total = 0

    if not folders:
        raise FileNotFoundError("No simulation files found")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    print("UrbanTwinAI Dataset Consolidation")
    print("=" * 50)
    print("Simulation runs:", len(folders))

    for index, path in enumerate(folders):
        folder = path.parent
        meta = json.loads(
            (folder / "metadata.json").read_text()
        )

        records = []

        for _, interval in ET.iterparse(path, events=("end",)):
            if interval.tag != "interval":
                continue

            end = float(interval.get("end"))

            for edge in interval.findall("edge"):
                row = {
                    "simulation_id": folder.name,
                    "scenario": meta["scenario"],
                    "seed": meta["seed"],
                    "duration_seconds": meta["duration_seconds"],
                    "road_id": edge.get("id"),
                    "time_seconds": end,
                    "minute": int(end / 60)
                }

                for feature in FEATURES:
                    row[feature] = edge.get(feature)

                records.append(row)

            interval.clear()

        if len(records) != meta["records"]:
            raise ValueError(f"Record mismatch: {folder.name}")

        df = pd.DataFrame(records)

        for feature in FEATURES:
            df[feature] = pd.to_numeric(
                df[feature], errors="coerce"
            )

        df = df.replace([np.inf, -np.inf], np.nan)

        df = df.drop_duplicates(
            subset=["simulation_id", "road_id", "time_seconds"]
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

        df = df.sort_values(["road_id", "time_seconds"])

        df.to_csv(
            TEMP,
            mode="w" if index == 0 else "a",
            header=index == 0,
            index=False
        )

        total += len(df)

        print(f"{folder.name}: {len(df):,} valid records", flush=True)

    TEMP.replace(OUTPUT)

    print("=" * 50)
    print("CONSOLIDATION COMPLETED")
    print(f"Total records: {total:,}")
    print(f"Total columns: {len(df.columns)}")
    print(f"Dataset size: {OUTPUT.stat().st_size / 1024**2:.2f} MB")
    print("Saved to:", OUTPUT)

if __name__ == "__main__":
    main()
