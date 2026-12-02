from pathlib import Path
import json
import time
import joblib
import pandas as pd
import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/processed/traffic"
MODELS = DATA / "models"
REPORTS = DATA / "evaluation"

REPORTS.mkdir(parents=True, exist_ok=True)

CLASSES = [
    "Free Flow",
    "Moderate",
    "Heavy",
    "Severe"
]

LABELS = [0, 1, 2, 3]


def metrics(y, pred):

    return {
        "accuracy": float(
            accuracy_score(y, pred)
        ),
        "macro_f1": float(
            f1_score(
                y, pred, labels=LABELS,
                average="macro", zero_division=0
            )
        ),
        "weighted_f1": float(
            f1_score(
                y, pred, average="weighted",
                zero_division=0
            )
        ),
        "macro_precision": float(
            precision_score(
                y, pred, labels=LABELS,
                average="macro", zero_division=0
            )
        ),
        "macro_recall": float(
            recall_score(
                y, pred, labels=LABELS,
                average="macro", zero_division=0
            )
        ),
        "balanced_accuracy": float(
            balanced_accuracy_score(y, pred)
        )
    }


def main():

    print("=" * 60)
    print("URBANTWINAI - FINAL INDEPENDENT TEST")
    print("=" * 60)

    metadata = json.loads(
        (DATA / "traffic_features.json").read_text()
    )

    features = metadata["model_features"]

    df = pd.read_parquet(
        DATA / "splits/test.parquet"
    )

    if not (set(df['seed'].unique()) == {2026}):
        raise ValueError('Data integrity check failed: evaluate_model.py, original line 92')

    model = joblib.load(
        MODELS / "lightgbm.joblib"
    )

    X = df[features].astype("float32")
    y = df["target_class"].to_numpy()

    baseline = df["current_class"].to_numpy()

    print(f"\nIndependent test records: {len(df):,}")
    print(f"Input features: {len(features)}")
    print("Test seed: 2026")

    start = time.perf_counter()

    predictions = model.predict(X)

    elapsed = time.perf_counter() - start

    results = {
        "model": "LightGBM",
        "test_seed": 2026,
        "test_records": len(df),
        "prediction_horizon_minutes": 5,
        "baseline": metrics(y, baseline),
        "lightgbm": metrics(y, predictions),
        "inference_seconds": elapsed,
        "predictions_per_second": len(df) / elapsed
    }

    print("\nPERSISTENCE BASELINE")
    print(json.dumps(results["baseline"], indent=2))

    print("\nLIGHTGBM FINAL TEST")
    print(json.dumps(results["lightgbm"], indent=2))

    print("\nCLASSIFICATION REPORT")

    print(classification_report(
        y,
        predictions,
        labels=LABELS,
        target_names=CLASSES,
        zero_division=0
    ))

    report = classification_report(
        y,
        predictions,
        labels=LABELS,
        target_names=CLASSES,
        output_dict=True,
        zero_division=0
    )

    pd.DataFrame(report).T.to_csv(
        REPORTS / "classification_report.csv"
    )

    df["prediction"] = predictions

    scenario_results = []

    for scenario, group in df.groupby(
        "scenario", observed=True
    ):

        actual = group["target_class"]
        predicted = group["prediction"]
        current = group["current_class"]

        model_metrics = metrics(actual, predicted)
        baseline_metrics = metrics(actual, current)

        scenario_results.append({
            "scenario": str(scenario),
            "records": len(group),
            "baseline_accuracy":
                baseline_metrics["accuracy"],
            "model_accuracy":
                model_metrics["accuracy"],
            "baseline_macro_f1":
                baseline_metrics["macro_f1"],
            "model_macro_f1":
                model_metrics["macro_f1"],
            "f1_improvement_pp": (
                model_metrics["macro_f1"]
                - baseline_metrics["macro_f1"]
            ) * 100
        })

    scenario_report = pd.DataFrame(
        scenario_results
    )

    print("\nSCENARIO-WISE PERFORMANCE")
    print(scenario_report.round(4).to_string(index=False))

    scenario_report.to_csv(
        REPORTS / "scenario_performance.csv",
        index=False
    )

    for name, pred in [
        ("lightgbm", predictions),
        ("persistence", baseline)
    ]:

        cm = confusion_matrix(
            y, pred, labels=LABELS
        )

        pd.DataFrame(
            cm,
            index=CLASSES,
            columns=CLASSES
        ).to_csv(
            REPORTS / f"{name}_confusion_matrix.csv"
        )

        fig, ax = plt.subplots(figsize=(8, 7))

        ConfusionMatrixDisplay(
            confusion_matrix=cm,
            display_labels=CLASSES
        ).plot(
            ax=ax,
            cmap="Blues",
            values_format="d"
        )

        ax.set_title(
            f"UrbanTwinAI - {name.title()} Confusion Matrix"
        )

        plt.tight_layout()

        plt.savefig(
            REPORTS / f"{name}_confusion_matrix.png",
            dpi=200
        )

        plt.close(fig)

    results["scenario_performance"] = scenario_results

    results["accuracy_improvement_pp"] = (
        results["lightgbm"]["accuracy"]
        - results["baseline"]["accuracy"]
    ) * 100

    results["macro_f1_improvement_pp"] = (
        results["lightgbm"]["macro_f1"]
        - results["baseline"]["macro_f1"]
    ) * 100

    (REPORTS / "final_test_results.json").write_text(
        json.dumps(results, indent=2)
    )

    print("\n" + "=" * 60)
    print("FINAL TEST SUMMARY")
    print("=" * 60)

    print(
        f"Model accuracy: "
        f"{results['lightgbm']['accuracy'] * 100:.2f}%"
    )

    print(
        f"Baseline accuracy: "
        f"{results['baseline']['accuracy'] * 100:.2f}%"
    )

    print(
        f"Model macro F1: "
        f"{results['lightgbm']['macro_f1'] * 100:.2f}%"
    )

    print(
        f"Accuracy improvement: "
        f"{results['accuracy_improvement_pp']:+.2f} pp"
    )

    print(
        f"Macro F1 improvement: "
        f"{results['macro_f1_improvement_pp']:+.2f} pp"
    )

    print(f"Inference time: {elapsed:.2f} seconds")

    print(
        f"Predictions per second: "
        f"{results['predictions_per_second']:,.0f}"
    )

    print("\nReports saved to:", REPORTS)
    print("FINAL MODEL EVALUATION COMPLETED")


if __name__ == "__main__":
    main()
