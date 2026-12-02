from pathlib import Path
import pandas as pd
import numpy as np
import json

ROOT = Path(__file__).resolve().parents[2]

INPUT = ROOT / "data/processed/traffic/traffic_dataset_full.csv"
OUTPUT = ROOT / "data/processed/traffic/traffic_features.parquet"
METADATA = OUTPUT.with_suffix(".json")

HORIZON = 5
LAGS = [1, 3, 5]

KEYS = ["simulation_id", "road_id", "minute"]

FEATURES = [
    "speed_kmh",
    "speedRelative",
    "density",
    "laneDensity",
    "occupancy",
    "waitingTime",
    "timeLoss",
    "flow",
    "entered",
    "left",
    "sampledSeconds",
    "congestion_score"
]

LABELS = {
    "Free Flow": 0,
    "Moderate": 1,
    "Heavy": 2,
    "Severe": 3
}


def main():

    print("=" * 60)
    print("URBANTWINAI - FEATURE ENGINEERING")
    print("=" * 60)

    print("\nLoading traffic dataset...", flush=True)

    columns = KEYS + [
        "scenario",
        "seed",
        "congestion_level"
    ] + FEATURES

    df = pd.read_csv(INPUT, usecols=columns)

    print(f"Original records: {len(df):,}")

    df = df[df["sampledSeconds"] > 0].copy()

    print(f"Valid observations: {len(df):,}")

    for col in FEATURES:
        df[col] = df[col].astype("float32")

    df["minute"] = df["minute"].astype("int16")
    df["seed"] = df["seed"].astype("int32")

    df["simulation_id"] = df["simulation_id"].astype("category")
    df["road_id"] = df["road_id"].astype("category")
    df["scenario"] = df["scenario"].astype("category")

    df = df.sort_values(KEYS).reset_index(drop=True)

    if df.duplicated(KEYS).any():
        raise ValueError("Duplicate observation keys found")

    base = df[KEYS + FEATURES].copy()

    print("\nGenerating historical features...", flush=True)

    lag_features = []

    for lag in LAGS:

        history = base.copy()
        history["minute"] += lag

        renamed = {
            col: f"{col}_lag_{lag}"
            for col in FEATURES
        }

        history = history.rename(columns=renamed)

        df = df.merge(
            history,
            on=KEYS,
            how="left",
            validate="one_to_one"
        )

        lag_features.extend(renamed.values())

        print(f"Completed {lag}-minute lag", flush=True)

        del history

    print("\nGenerating traffic trend features...", flush=True)

    trend_features = []

    for col in [
        "speed_kmh",
        "density",
        "occupancy",
        "congestion_score"
    ]:

        name = f"{col}_change_5min"

        df[name] = df[col] - df[f"{col}_lag_5"]

        trend_features.append(name)

    for lag in LAGS:

        name = f"history_available_{lag}"

        df[name] = (
            df[f"speed_kmh_lag_{lag}"].notna()
        ).astype("int8")

        trend_features.append(name)

    print("\nCreating five-minute prediction targets...", flush=True)

    future = df[
        KEYS + [
            "congestion_level",
            "congestion_score",
            "speed_kmh"
        ]
    ].copy()

    future["minute"] -= HORIZON

    future = future.rename(columns={
        "congestion_level": "target_congestion",
        "congestion_score": "target_congestion_score",
        "speed_kmh": "target_speed_kmh"
    })

    before = len(df)

    df = df.merge(
        future,
        on=KEYS,
        how="inner",
        validate="one_to_one"
    )

    print(f"Records without future target: {before - len(df):,}")

    df["target_class"] = (
        df["target_congestion"]
        .map(LABELS)
        .astype("int8")
    )

    df["current_class"] = (
        df["congestion_level"]
        .map(LABELS)
        .astype("int8")
    )

    model_features = (
        FEATURES
        + lag_features
        + trend_features
        + ["minute"]
    )

    df = df.replace([np.inf, -np.inf], np.nan)

    print("\nSaving engineered dataset...", flush=True)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    df.to_parquet(
        OUTPUT,
        index=False,
        compression="snappy"
    )

    metadata = {
        "prediction_horizon_minutes": HORIZON,
        "historical_lags_minutes": LAGS,
        "records": len(df),
        "feature_count": len(model_features),
        "model_features": model_features,
        "class_mapping": LABELS,
        "classification_target": "target_class",
        "regression_targets": [
            "target_speed_kmh",
            "target_congestion_score"
        ],
        "source": "SUMO simulated traffic"
    }

    METADATA.write_text(
        json.dumps(metadata, indent=2)
    )

    print("\n" + "=" * 60)
    print("FEATURE ENGINEERING COMPLETED")
    print("=" * 60)

    print(f"Training-ready records: {len(df):,}")
    print(f"Total columns: {len(df.columns)}")
    print(f"Model features: {len(model_features)}")
    print(f"Prediction horizon: {HORIZON} minutes")
    print(f"Unique roads: {df['road_id'].nunique():,}")
    print(f"Simulation runs: {df['simulation_id'].nunique()}")

    print("\nTarget congestion distribution:")
    print(df["target_congestion"].value_counts())

    print("\nRecords per random seed:")
    print(df["seed"].value_counts())

    print("\nHistorical feature availability:")
    for lag in LAGS:
        available = df[f"history_available_{lag}"].mean()
        print(f"{lag} minute lag: {available * 100:.2f}%")

    print("\nPersistence baseline accuracy:")
    accuracy = (
        df["current_class"] == df["target_class"]
    ).mean()

    print(f"{accuracy * 100:.2f}%")

    print(
        f"\nDataset size: "
        f"{OUTPUT.stat().st_size / 1024**2:.2f} MB"
    )

    print("Dataset:", OUTPUT)
    print("Metadata:", METADATA)


if __name__ == "__main__":
    main()
