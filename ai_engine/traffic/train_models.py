from pathlib import Path
import json
import time
import gc
import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    balanced_accuracy_score,
    classification_report
)
from sklearn.utils.class_weight import compute_sample_weight
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier

if __package__:
    from .experiment_tracking import track_validation
else:
    from experiment_tracking import track_validation

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/processed/traffic"
SPLITS = DATA / "splits"
MODELS = DATA / "models"

MODELS.mkdir(parents=True, exist_ok=True)

CLASSES = ["Free Flow", "Moderate", "Heavy", "Severe"]


def evaluate(y_true, y_pred):

    return {
        "accuracy": float(
            accuracy_score(y_true, y_pred)
        ),
        "macro_f1": float(
            f1_score(y_true, y_pred, average="macro",
                     zero_division=0)
        ),
        "weighted_f1": float(
            f1_score(y_true, y_pred, average="weighted",
                     zero_division=0)
        ),
        "macro_precision": float(
            precision_score(y_true, y_pred,
                            average="macro",
                            zero_division=0)
        ),
        "macro_recall": float(
            recall_score(y_true, y_pred,
                         average="macro",
                         zero_division=0)
        ),
        "balanced_accuracy": float(
            balanced_accuracy_score(y_true, y_pred)
        )
    }


def main():

    print("=" * 60)
    print("URBANTWINAI - AI MODEL TRAINING")
    print("=" * 60)

    metadata = json.loads(
        (DATA / "traffic_features.json").read_text()
    )

    features = metadata["model_features"]

    columns = features + [
        "target_class",
        "current_class"
    ]

    print("\nLoading training and validation data...")

    train = pd.read_parquet(
        SPLITS / "train.parquet",
        columns=columns
    )

    val = pd.read_parquet(
        SPLITS / "validation.parquet",
        columns=columns
    )

    X_train = train[features].astype("float32")
    y_train = train["target_class"].to_numpy()

    X_val = val[features].astype("float32")
    y_val = val["target_class"].to_numpy()

    print(f"Training records: {len(train):,}")
    print(f"Validation records: {len(val):,}")
    print(f"Input features: {len(features)}")

    weights = compute_sample_weight(
        class_weight="balanced",
        y=y_train
    )

    results = {}

    print("\nPERSISTENCE BASELINE")

    baseline = val["current_class"].to_numpy()

    results["persistence"] = evaluate(
        y_val, baseline
    )

    print(json.dumps(
        results["persistence"], indent=2
    ))

    models = {

        "random_forest": RandomForestClassifier(
            n_estimators=100,
            max_depth=16,
            min_samples_leaf=5,
            max_features="sqrt",
            n_jobs=2,
            random_state=42
        ),

        "xgboost": XGBClassifier(
            n_estimators=250,
            max_depth=6,
            learning_rate=0.08,
            subsample=0.85,
            colsample_bytree=0.85,
            objective="multi:softprob",
            num_class=4,
            eval_metric="mlogloss",
            tree_method="hist",
            device="cpu",
            n_jobs=2,
            random_state=42
        ),

        "lightgbm": LGBMClassifier(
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
    }

    for name, model in models.items():

        print("\n" + "=" * 60)
        print(f"TRAINING: {name.upper()}", flush=True)
        print("=" * 60)

        start = time.perf_counter()

        model.fit(
            X_train,
            y_train,
            sample_weight=weights
        )

        training_time = time.perf_counter() - start

        start = time.perf_counter()
        predictions = model.predict(X_val)
        inference_time = time.perf_counter() - start

        metrics = evaluate(y_val, predictions)

        metrics["training_seconds"] = round(
            training_time, 2
        )

        metrics["inference_seconds"] = round(
            inference_time, 4
        )

        results[name] = metrics

        joblib.dump(
            model,
            MODELS / f"{name}.joblib",
            compress=3
        )

        track_validation(
            name, model, metrics, results["persistence"], features,
            len(train), len(val), MODELS / f"{name}.joblib"
        )

        print(json.dumps(metrics, indent=2))

        print("\nClassification report:")

        print(classification_report(
            y_val,
            predictions,
            labels=[0, 1, 2, 3],
            target_names=CLASSES,
            zero_division=0
        ))

        if hasattr(model, "feature_importances_"):

            importance = pd.DataFrame({
                "feature": features,
                "importance": model.feature_importances_
            }).sort_values(
                "importance", ascending=False
            )

            importance.to_csv(
                MODELS / f"{name}_importance.csv",
                index=False
            )

        print(f"Model saved: {name}.joblib")

        gc.collect()

    results_path = MODELS / "validation_results.json"

    results_path.write_text(
        json.dumps(results, indent=2)
    )

    comparison = pd.DataFrame(results).T

    print("\n" + "=" * 60)
    print("VALIDATION MODEL COMPARISON")
    print("=" * 60)

    print(comparison.round(4).to_string())

    best = max(
        models,
        key=lambda name: results[name]["macro_f1"]
    )

    print(f"\nBest candidate ML model: {best}")

    improvement = (
        results[best]["macro_f1"]
        - results["persistence"]["macro_f1"]
    ) * 100

    print(
        "Macro F1 difference over baseline: "
        f"{improvement:+.2f} percentage points"
    )

    print("\nTest dataset remains untouched.")
    print("MODEL TRAINING COMPLETED")


if __name__ == "__main__":
    main()
