from pathlib import Path
from functools import lru_cache
from threading import Lock
import hashlib
import json
import time

import numpy as np
import pandas as pd
import lightgbm as lgb

ROOT = Path(__file__).resolve().parents[2]

PACKAGE = ROOT / "models/traffic"

REPLAY = PACKAGE / "replay"

if not (REPLAY / "manifest.json").exists():
    REPLAY = ROOT / "data/processed/traffic/replay"

CLASSES = [
    "Free Flow",
    "Moderate",
    "Heavy",
    "Severe"
]

HORIZON = 5

PREDICTION_LOCK = Lock()


def safe_number(value):

    if pd.isna(value):
        return None

    value = float(value)

    return round(value, 4) if np.isfinite(value) else None


@lru_cache(maxsize=1)
def load_model():

    manifest = json.loads(
        (PACKAGE / "manifest.json").read_text()
    )

    metadata = json.loads(
        (PACKAGE / "feature_metadata.json").read_text()
    )

    model_path = PACKAGE / "lightgbm_model.txt"

    checksum = hashlib.sha256(
        model_path.read_bytes()
    ).hexdigest()

    if checksum != manifest["sha256"]:
        raise RuntimeError("Model integrity check failed")

    model = lgb.Booster(
        model_file=str(model_path)
    )

    features = metadata["model_features"]

    if model.feature_name() != features:
        raise RuntimeError("Model feature mismatch")

    if manifest["classes"] != CLASSES:
        raise RuntimeError("Class mapping mismatch")

    if model.num_model_per_iteration() != len(CLASSES):
        raise RuntimeError("Model class count mismatch")

    return model, features, manifest


@lru_cache(maxsize=1)
def replay_manifest():

    return json.loads(
        (REPLAY / "manifest.json").read_text()
    )


def scenario_info(scenario):

    for item in replay_manifest()["scenarios"]:

        if item["scenario"] == scenario:
            return item

    raise ValueError(f"Unknown scenario: {scenario}")


@lru_cache(maxsize=2)
def load_scenario(scenario):

    info = scenario_info(scenario)

    df = pd.read_parquet(
        REPLAY / info["file"]
    )

    return df


def model_status():

    model, features, manifest = load_model()

    replay = replay_manifest()

    return {
        "status": "ready",
        "model": manifest["model_name"],
        "version": manifest["model_version"],
        "features": len(features),
        "prediction_horizon_minutes": HORIZON,
        "classes": CLASSES,
        "simulation_seed": replay["seed"],
        "available_scenarios": len(
            replay["scenarios"]
        ),
        "replay_records": replay["total_records"],
        "real_world_validated": False,
        "data_source": "SUMO simulation replay"
    }


def model_performance():

    return json.loads(
        (PACKAGE / "evaluation.json").read_text()
    )


def predict_frame(scenario, minute, road_id=None):

    info = scenario_info(scenario)

    if minute not in info["available_minutes"]:
        raise ValueError(
            f"Minute {minute} is unavailable"
        )

    if minute + HORIZON > info["last_minute"]:
        raise ValueError(
            "Forecast extends beyond simulation duration"
        )

    model, features, manifest = load_model()

    df = load_scenario(scenario)

    frame = df[df["minute"] == minute]

    if road_id is not None:

        frame = frame[
            frame["road_id"] == str(road_id)
        ]

    if frame.empty:

        return {
            "scenario": scenario,
            "minute": minute,
            "forecast_minute": minute + HORIZON,
            "status": "unavailable",
            "predictions": [],
            "reason": "No observed road measurements"
        }

    X = frame[features].astype("float32")

    start = time.perf_counter()

    with PREDICTION_LOCK:

        probabilities = model.predict(
            X,
            num_threads=2
        )

    elapsed = time.perf_counter() - start

    predictions = np.argmax(
        probabilities,
        axis=1
    )

    roads = []

    for i, (_, row) in enumerate(frame.iterrows()):

        current = int(row["current_class"])

        predicted = int(predictions[i])

        if predicted > current:
            trend = "worsening"

        elif predicted < current:
            trend = "improving"

        else:
            trend = "stable"

        roads.append({
            "road_id": str(row["road_id"]),
            "current_congestion": CLASSES[current],
            "predicted_congestion": CLASSES[predicted],
            "current_class": current,
            "predicted_class": predicted,
            "trend": trend,
            "speed_kmh": safe_number(
                row["speed_kmh"]
            ),
            "density": safe_number(
                row["density"]
            ),
            "occupancy": safe_number(
                row["occupancy"]
            ),
            "waiting_seconds": safe_number(
                row["waitingTime"]
            ),
            "time_loss_seconds": safe_number(
                row["timeLoss"]
            ),
            "sampled_seconds": safe_number(
                row["sampledSeconds"]
            ),
            "congestion_score": safe_number(
                row["congestion_score"]
            ),
            "model_probability": round(
                float(probabilities[i][predicted]), 4
            ),
            "class_probabilities": {
                name: round(
                    float(probabilities[i][j]), 4
                )
                for j, name in enumerate(CLASSES)
            },
            "historical_availability": {
                str(lag): bool(
                    row[f"history_available_{lag}"]
                )
                for lag in [1, 3, 5]
            }
        })

    distribution = {
        name: int(np.sum(predictions == i))
        for i, name in enumerate(CLASSES)
    }

    worsening = [
        road for road in roads
        if road["trend"] == "worsening"
    ]

    severe = [
        road for road in roads
        if road["predicted_class"] == 3
    ]

    emerging_hotspots = [
        road for road in severe
        if road["current_class"] < 3
    ]

    emerging_hotspots.sort(
        key=lambda road: road["model_probability"],
        reverse=True
    )

    return {
        "status": "ready",
        "scenario": scenario,
        "minute": minute,
        "forecast_minute": minute + HORIZON,
        "prediction_horizon_minutes": HORIZON,
        "model": manifest["model_name"],
        "data_source": "SUMO simulation replay",
        "real_time_traffic": False,
        "probabilities_calibrated": False,
        "observed_roads": len(roads),
        "inference_ms": round(elapsed * 1000, 2),
        "distribution": distribution,
        "worsening_roads": len(worsening),
        "predicted_severe_roads": len(severe),
        "emerging_hotspots": emerging_hotspots[:10],
        "predictions": roads
    }


if __name__ == "__main__":

    print("=" * 60)
    print("URBANTWINAI - AI INFERENCE ENGINE")
    print("=" * 60)

    print("\nMODEL STATUS")

    print(json.dumps(
        model_status(),
        indent=2
    ))

    print("\nSCENARIO INFERENCE TEST")

    for info in replay_manifest()["scenarios"]:

        scenario = info["scenario"]

        result = predict_frame(
            scenario,
            minute=60
        )

        assert result["status"] == "ready"

        assert sum(
            result["distribution"].values()
        ) == result["observed_roads"]

        assert result["forecast_minute"] == 65

        print(f"\nScenario: {scenario}")

        print(
            "Observed roads:",
            result["observed_roads"]
        )

        print(
            "Predicted distribution:",
            result["distribution"]
        )

        print(
            "Worsening roads:",
            result["worsening_roads"]
        )

        print(
            "Emerging severe hotspots:",
            len(result["emerging_hotspots"])
        )

        print(
            "Inference time:",
            result["inference_ms"],
            "ms"
        )

    print("\nINDIVIDUAL ROAD PREDICTION")

    result = predict_frame(
        "morning_rush",
        minute=60
    )

    road_id = result["predictions"][0]["road_id"]

    individual = predict_frame(
        "morning_rush",
        minute=60,
        road_id=road_id
    )

    assert len(individual["predictions"]) == 1

    print(json.dumps(
        individual["predictions"][0],
        indent=2
    ))

    print("\nUNAVAILABLE ROAD TEST")

    missing = predict_frame(
        "morning_rush",
        minute=60,
        road_id="nonexistent_road"
    )

    assert missing["status"] == "unavailable"

    print("Missing road handling: PASSED")

    print("\nSIMULATION BOUNDARY TEST")

    try:

        predict_frame(
            "morning_rush",
            minute=240
        )

    except ValueError:

        print("Forecast boundary handling: PASSED")

    else:

        raise AssertionError(
            "Forecast boundary validation failed"
        )

    print("\nALL INFERENCE TESTS PASSED")
    print("AI INFERENCE ENGINE READY")
