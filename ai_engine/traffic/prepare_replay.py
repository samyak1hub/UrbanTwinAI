from pathlib import Path
import json
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from ai_engine.traffic.feature_engineering import (
    FEATURES, KEYS, LAGS, LABELS
)

ROOT = Path(__file__).resolve().parents[2]

SOURCE = ROOT / "data/processed/traffic/traffic_dataset_full.csv"

OUTPUT = ROOT / "data/processed/traffic/replay"

PACKAGE = ROOT / "models/traffic"

OUTPUT.mkdir(parents=True, exist_ok=True)

SEED = 2026

metadata = json.loads(
    (PACKAGE / "feature_metadata.json").read_text()
)

model_features = metadata["model_features"]

print("=" * 60)
print("URBANTWINAI - SIMULATION REPLAY PREPARATION")
print("=" * 60)

columns = KEYS + [
    "scenario",
    "seed",
    "congestion_level"
] + FEATURES

print("\nLoading simulation measurements...", flush=True)

df = pd.read_csv(
    SOURCE,
    usecols=columns,
    dtype={"road_id": str}
)

df = df[
    (df["seed"] == SEED) &
    (df["sampledSeconds"] > 0)
].copy()

print(f"Replay observations: {len(df):,}")

for col in FEATURES:
    df[col] = df[col].astype("float32")

df["minute"] = df["minute"].astype("int16")

if not (not df.duplicated(KEYS).any()):
    raise ValueError('Data integrity check failed: prepare_replay.py, original line 60')

scenarios = sorted(df["scenario"].unique())

manifest = {
    "source": "SUMO simulation replay",
    "seed": SEED,
    "prediction_horizon_minutes": 5,
    "feature_count": len(model_features),
    "real_time_traffic": False,
    "storage_layout": "minute_row_groups",
    "compression": "zstd",
    "scenarios": []
}

for scenario in scenarios:

    print("\n" + "=" * 50)
    print("PREPARING:", scenario.upper())

    replay = df[
        df["scenario"] == scenario
    ].copy()

    replay = replay.sort_values(KEYS)

    base = replay[KEYS + FEATURES].copy()

    for lag in LAGS:

        history = base.copy()

        history["minute"] += lag

        history = history.rename(columns={
            col: f"{col}_lag_{lag}"
            for col in FEATURES
        })

        replay = replay.merge(
            history,
            on=KEYS,
            how="left",
            validate="one_to_one"
        )

    for col in [
        "speed_kmh",
        "density",
        "occupancy",
        "congestion_score"
    ]:

        replay[f"{col}_change_5min"] = (
            replay[col] -
            replay[f"{col}_lag_5"]
        )

    for lag in LAGS:

        replay[f"history_available_{lag}"] = (
            replay[f"speed_kmh_lag_{lag}"]
            .notna()
            .astype("int8")
        )

    replay["current_class"] = (
        replay["congestion_level"]
        .map(LABELS)
        .astype("int8")
    )

    replay = replay.replace(
        [np.inf, -np.inf],
        np.nan
    )

    if not (all((col in replay.columns for col in model_features))):
        raise ValueError('Data integrity check failed: prepare_replay.py, original line 137')

    if not (not any((col.startswith('target_') for col in replay.columns))):
        raise ValueError('Data integrity check failed: prepare_replay.py, original line 142')

    replay = replay[
        [
            "road_id",
            "scenario",
            "seed",
            "simulation_id",
            "congestion_level",
            "current_class"
        ] + model_features
    ]

    replay = replay.sort_values(
        ["minute", "road_id"]
    ).reset_index(drop=True)

    path = OUTPUT / f"{scenario}.parquet"

    schema = pa.Table.from_pandas(
        replay,
        preserve_index=False
    ).schema

    temp = path.with_suffix(".parquet.tmp")

    with pq.ParquetWriter(
        temp,
        schema,
        compression="zstd"
    ) as writer:

        for minute, group in replay.groupby(
            "minute",
            sort=True
        ):

            table = pa.Table.from_pandas(
                group,
                schema=schema,
                preserve_index=False
            )

            writer.write_table(table)

    parquet = pq.ParquetFile(temp)

    if not (parquet.metadata.num_rows == len(replay)):
        raise ValueError('Data integrity check failed: prepare_replay.py, original line 192')

    if not (parquet.metadata.num_row_groups == replay['minute'].nunique()):
        raise ValueError('Data integrity check failed: prepare_replay.py, original line 194')

    del parquet

    temp.replace(path)

    info = {
        "scenario": scenario,
        "file": path.name,
        "records": len(replay),
        "row_groups": int(replay["minute"].nunique()),
        "unique_roads": int(
            replay["road_id"].nunique()
        ),
        "first_minute": int(
            replay["minute"].min()
        ),
        "last_minute": int(
            replay["minute"].max()
        ),
        "available_minutes": sorted(
            int(m)
            for m in replay["minute"].unique()
        ),
        "size_mb": round(
            path.stat().st_size / 1024**2,
            2
        )
    }

    manifest["scenarios"].append(info)

    print("Records:", f"{info['records']:,}")
    print("Unique roads:", info["unique_roads"])
    print("First minute:", info["first_minute"])
    print("Last minute:", info["last_minute"])
    print("Model features:", len(model_features))
    print("File size:", info["size_mb"], "MB")
    print("Future target leakage: NONE")

manifest["total_records"] = sum(
    item["records"]
    for item in manifest["scenarios"]
)

manifest["total_size_mb"] = round(
    sum(
        item["size_mb"]
        for item in manifest["scenarios"]
    ),
    2
)

(OUTPUT / "manifest.json").write_text(
    json.dumps(manifest, indent=2)
)

print("\n" + "=" * 60)
print("REPLAY DATASET SUMMARY")
print("=" * 60)

print("Scenarios:", len(scenarios))
print("Total records:", f"{manifest['total_records']:,}")
print("Total size:", manifest["total_size_mb"], "MB")
print("Prediction horizon: 5 minutes")
print("Future target dependency: NONE")
print("Output directory:", OUTPUT)
print("SIMULATION REPLAY PREPARATION COMPLETED")
