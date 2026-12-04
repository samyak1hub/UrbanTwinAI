"""Pure read-only adapters; no network calls or operational actions."""
from datetime import datetime, timedelta
from math import isfinite
from .contracts import Observation

def metric(module, name, value, unit, source, kind, at, scope, limitations, stale=False):
    valid = type(value) in (int, float) and isfinite(value) and value >= 0
    return Observation(module, name, float(value) if valid else None, unit,
                       source, kind, at if valid else None, scope,
                       ("stale" if stale else "available") if valid else "missing",
                       tuple(limitations))

def traffic(payload, evaluated_at):
    ready = payload.get("status") == "ready"
    scope = f"SUMO replay: {payload.get('scenario')}, minute {payload.get('minute')}"
    return metric("traffic", "predicted_severe_roads", payload.get("predicted_severe_roads") if ready else None,
                  "roads", "SUMO / traffic model", "simulation", evaluated_at, scope,
                  ("Timestamp is evaluation time, not real traffic observation.", "Not real-world validated."))

def flood(payload, evaluated_at):
    value = payload.get("mean_score")
    if type(value) not in (int, float) or not 0 <= value <= 100 or not payload.get("available"):
        value = None
    return metric("flood", "mean_susceptibility", value, "index 0-100", "UrbanTwin flood model",
                  "heuristic", evaluated_at, "Roads with available terrain indicators",
                  ("Timestamp is scenario evaluation time.", "Not flood depth or probability."))

def environment(payload, now):
    candidates = []
    if payload.get("status") == "available":
        for t, v in zip(payload.get("times", []), payload.get("pollutants", {}).get("pm2_5", [])):
            try:
                at = datetime.fromisoformat(t)
                if at.utcoffset() is not None and at <= now:
                    candidates.append((at, v))
            except (ValueError, TypeError):
                continue
    at, value = max(candidates, key=lambda item: item[0]) if candidates else (now, None)
    return metric("environment", "pm2_5", value, "μg/m³", "Open-Meteo / CAMS global",
                  "modeled", at, "Nagpur approximately 45 km model grid",
                  ("Not station observations or street-level exposure.",), now-at >= timedelta(hours=1))

def energy(payload):
    balance = payload.get("balance", {})
    value = balance.get("totals", {}).get("deficit_kwh") if balance.get("complete") else None
    rows = balance.get("rows", [])
    try:
        at = datetime.fromisoformat(rows[-1]["interval_end_utc"])
        if at.utcoffset() is None:
            raise ValueError("Missing timezone")
    except (IndexError, KeyError, ValueError, TypeError):
        at, value = None, None
    return metric("energy", "scenario_deficit", value, "kWh", "UrbanTwin synthetic demand and PV",
                  "simulation", at, "Hypothetical 24-hour system",
                  ("Timestamp is interval end, not measurement.", "Mode: "+str(payload.get("mode", "unknown")),
                   "Not measured utility demand or outage risk."), payload.get("mode") == "historical_forecast_replay")
