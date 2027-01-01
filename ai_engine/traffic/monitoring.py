"""Bounded, process-local traffic telemetry. No road IDs or raw requests retained."""
from collections import Counter
from functools import wraps
import logging
import math
import os
from threading import Lock

logger = logging.getLogger(__name__)
WINDOW = 10  # non-overlapping batches of full frames, per scenario
THRESHOLD = 0.20  # total variation distance, not a statistical significance level


def speed_bin(value):
    if value is None or not math.isfinite(value):
        return "missing"
    return str(min(10, max(0, int(value // 10))))  # 10 km/h bins, last is 100+


def distance(a, b):
    na, nb = sum(a.values()), sum(b.values())
    return 0.5 * sum(abs(a[k] / na - b[k] / nb) for k in a.keys() | b.keys())


class Monitor:
    def __init__(self):
        self.lock = Lock()
        self.groups = {}
        self.errors = 0

    def observe(self, result):
        if result["status"] != "ready" or not result["predictions"]:
            return
        scenario = result["scenario"]
        rows = result["predictions"]
        counts = {
            "speed_kmh": Counter(speed_bin(r["speed_kmh"]) for r in rows),
            "current_class": Counter(r["current_class"] for r in rows),
            "predicted_class": Counter(r["predicted_class"] for r in rows),
        }
        fallbacks = sum(r["prediction_source"] == "persistence" for r in rows)
        with self.lock:
            group = self.groups.setdefault(scenario, {
                "frames": 0, "roads": 0, "fallbacks": 0, "total_ms": 0.0,
                "reference": None, "latest": None, "pending": {},
            })
            group["frames"] += 1
            group["roads"] += len(rows)
            group["fallbacks"] += fallbacks
            group["total_ms"] += result["inference_ms"]
            for key, hist in counts.items():
                group["pending"].setdefault(key, Counter()).update(hist)
            if group["frames"] % WINDOW:
                return
            batch = group["pending"]
            group["pending"] = {}
            if group["reference"] is None:
                group["reference"] = batch
                return
            scores = {k: distance(group["reference"][k], v) for k, v in batch.items()}
            alerts = [k for k, score in scores.items() if score >= THRESHOLD]
            group["latest"] = {"end_frame": group["frames"], "tv": scores,
                               "alerts": alerts, "counts": batch}
        if alerts:
            logger.warning("Traffic drift scenario=%s signals=%s tv=%s", scenario, alerts, scores)

    def snapshot(self):
        with self.lock:
            groups = {}
            for name, g in self.groups.items():
                groups[name] = {
                    "frames": g["frames"], "road_predictions": g["roads"],
                    "mean_inference_ms": g["total_ms"] / g["frames"],
                    "fallback_rate": g["fallbacks"] / g["roads"],
                    "reference": g["reference"], "latest": g["latest"],
                    "pending_frames": g["frames"] % WINDOW,
                }
            return {"window_frames": WINDOW, "threshold": THRESHOLD,
                    "errors": self.errors, "scenarios": groups}


def monitoring_enabled():
    """Enable by default only on the primary UrbanTwinAI Render service."""
    override = os.getenv("TRAFFIC_MONITORING")
    if override is not None:
        return override == "1"
    return os.getenv("RENDER_EXTERNAL_HOSTNAME") == "urbantwinai.onrender.com"


monitor = Monitor() if monitoring_enabled() else None


def monitored(function):
    if monitor is None:
        return function

    @wraps(function)
    def wrapped(scenario, minute, road_id=None):
        if road_id is not None:
            return function(scenario, minute, road_id)
        try:
            result = function(scenario, minute)
        except ValueError:  # existing request validation
            raise
        except Exception:
            with monitor.lock:
                monitor.errors += 1
            raise
        try:
            monitor.observe(result)
        except Exception:
            logger.exception("Skipping traffic telemetry sample")
        return result
    return wrapped
