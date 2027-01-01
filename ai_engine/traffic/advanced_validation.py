from pathlib import Path
import json
import time
import numpy as np
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    f1_score,
    balanced_accuracy_score
)
from sklearn.utils.class_weight import compute_sample_weight
from lightgbm import LGBMClassifier

if __package__:
    from .experiment_tracking import track_validation
else:
    from experiment_tracking import track_validation

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/processed/traffic"
MODELS = DATA / "models"

metadata = json.loads(
    (DATA / "traffic_features.json").read_text()
)

features = metadata["model_features"]

df = pd.read_parquet(
    DATA / "splits/train.parquet",
    columns=features + [
        "scenario",
        "target_class",
        "current_class"
    ]
)

scenarios = sorted(df["scenario"].unique())

print("=" * 60)
print("URBANTWINAI - ADVANCED MODEL VALIDATION")
print("=" * 60)

results = []

for scenario in scenarios:

    print(f"\nVALIDATING: {scenario.upper()}", flush=True)

    train = df[df["scenario"] != scenario]
    val = df[df["scenario"] == scenario]

    X_train = train[features].astype("float32")
    y_train = train["target_class"].to_numpy()

    X_val = val[features].astype("float32")
    y_val = val["target_class"].to_numpy()

    weights = compute_sample_weight(
        class_weight="balanced",
        y=y_train
    )

    model = LGBMClassifier(
        n_estimators=250,
        learning_rate=0.08,
        num_leaves=63,
        max_depth=10,
        min_child_samples=30,
        subsample=0.85,
        subsample_freq=1,
        colsample_bytree=0.85,
        objective="multiclass",
        num_class=4,
        n_jobs=2,
        random_state=42,
        verbosity=-1
    )

    start = time.perf_counter()

    model.fit(
        X_train,
        y_train,
        sample_weight=weights
    )

    predictions = model.predict(X_val)

    baseline = val["current_class"].to_numpy()

    result = {
        "scenario": str(scenario),
        "training_records": len(train),
        "validation_records": len(val),
        "baseline_accuracy": float(
            accuracy_score(y_val, baseline)
        ),
        "model_accuracy": float(
            accuracy_score(y_val, predictions)
        ),
        "baseline_macro_f1": float(
            f1_score(
                y_val, baseline,
                labels=[0, 1, 2, 3],
                average="macro",
                zero_division=0
            )
        ),
        "model_macro_f1": float(
            f1_score(
                y_val, predictions,
                labels=[0, 1, 2, 3],
                average="macro",
                zero_division=0
            )
        ),
        "balanced_accuracy": float(
            balanced_accuracy_score(
                y_val, predictions
            )
        ),
        "elapsed_seconds": round(
            time.perf_counter() - start, 2
        )
    }

    result["f1_improvement_pp"] = (
        result["model_macro_f1"]
        - result["baseline_macro_f1"]
    ) * 100

    results.append(result)

    track_validation(
        f"lightgbm-holdout-{scenario}", model,
        {"accuracy": result["model_accuracy"], "macro_f1": result["model_macro_f1"],
         "balanced_accuracy": result["balanced_accuracy"], "elapsed_seconds": result["elapsed_seconds"]},
        {"accuracy": result["baseline_accuracy"], "macro_f1": result["baseline_macro_f1"]},
        features, len(train), len(val), None
    )

    print(json.dumps(result, indent=2), flush=True)

report = pd.DataFrame(results)

report.to_csv(
    MODELS / "advanced_validation.csv",
    index=False
)

(MODELS / "advanced_validation.json").write_text(
    json.dumps(results, indent=2)
)

print("\n" + "=" * 60)
print("CROSS-VALIDATION SUMMARY")
print("=" * 60)

print(report.round(4).to_string(index=False))

print("\nMean model accuracy:",
      round(report["model_accuracy"].mean() * 100, 2))

print("Mean baseline accuracy:",
      round(report["baseline_accuracy"].mean() * 100, 2))

print("Mean model macro F1:",
      round(report["model_macro_f1"].mean() * 100, 2))

print("Mean baseline macro F1:",
      round(report["baseline_macro_f1"].mean() * 100, 2))

print("Mean F1 improvement (percentage points):",
      round(report["f1_improvement_pp"].mean(), 2))

print("\nFinal test dataset remains untouched.")
print("ADVANCED VALIDATION COMPLETED")
