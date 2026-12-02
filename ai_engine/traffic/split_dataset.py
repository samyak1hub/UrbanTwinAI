from pathlib import Path
import pandas as pd
import json

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/processed/traffic"

INPUT = DATA / "traffic_features.parquet"
METADATA = DATA / "traffic_features.json"

OUTPUT = DATA / "splits"
OUTPUT.mkdir(parents=True, exist_ok=True)


def main():

    print("=" * 60)
    print("URBANTWINAI - DATASET SPLITTING")
    print("=" * 60)

    df = pd.read_parquet(INPUT)

    metadata = json.loads(METADATA.read_text())
    features = metadata["model_features"]

    if not (not any((col.startswith('target_') for col in features))):
        raise ValueError('Target leakage detected')

    splits = {
        "train": df[df["seed"] == 123],
        "validation": df[df["seed"] == 42],
        "test": df[df["seed"] == 2026]
    }

    groups = {
        name: set(part["simulation_id"])
        for name, part in splits.items()
    }

    if not (not groups['train'] & groups['validation']):
        raise ValueError('Data integrity check failed: split_dataset.py, original line 41')
    if not (not groups['train'] & groups['test']):
        raise ValueError('Data integrity check failed: split_dataset.py, original line 42')
    if not (not groups['validation'] & groups['test']):
        raise ValueError('Data integrity check failed: split_dataset.py, original line 43')

    if not (sum((len(part) for part in splits.values())) == len(df)):
        raise ValueError('Data integrity check failed: split_dataset.py, original line 45')

    summary = {}

    for name, part in splits.items():

        path = OUTPUT / f"{name}.parquet"

        part.to_parquet(
            path,
            index=False,
            compression="snappy"
        )

        baseline = (
            part["current_class"] ==
            part["target_class"]
        ).mean()

        summary[name] = {
            "records": len(part),
            "simulation_runs": part[
                "simulation_id"
            ].nunique(),
            "roads": part["road_id"].nunique(),
            "persistence_accuracy": float(baseline)
        }

        print(f"\n{name.upper()} DATASET")
        print("-" * 45)
        print(f"Records: {len(part):,}")
        print(f"Features: {len(features)}")
        print("Simulation runs:",
              part["simulation_id"].nunique())
        print("Unique roads:",
              part["road_id"].nunique())

        print("\nScenario distribution:")
        print(part["scenario"].value_counts())

        print("\nTarget distribution:")
        print(part["target_congestion"].value_counts())

        print(
            f"\nPersistence accuracy: "
            f"{baseline * 100:.2f}%"
        )

        print("Saved:", path.name)

    (OUTPUT / "split_summary.json").write_text(
        json.dumps(summary, indent=2)
    )

    print("\n" + "=" * 60)
    print("DATASET SPLITTING COMPLETED")
    print("Simulation overlap: NONE")
    print("Model features:", len(features))
    print("Total records:", f"{len(df):,}")


if __name__ == "__main__":
    main()
