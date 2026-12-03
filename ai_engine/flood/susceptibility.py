"""Exploratory scenario index; not flood probability or operational advice."""
import math
from ai_engine.flood.rainfall import rainfall_balance

def assess_road(indicators, intensity_mm_h, duration_minutes, runoff_coefficient, drainage_mm_h):
    balance = rainfall_balance(intensity_mm_h, duration_minutes, runoff_coefficient, drainage_mm_h)
    if indicators.get("status") != "available":
        return {"status":"unavailable","score":None,"real_world_validated":False}
    depth = indicators["maximum_geometric_fill_m"]
    area = indicators["maximum_contributing_area_m2"]
    distance = indicators["waterway_distance_m"]
    if any(v is None or not math.isfinite(v) or v < 0 for v in (depth,area,distance)):
        return {"status":"unavailable","score":None,"real_world_validated":False}
    factors = {
        "depression": min(1,depth/2),
        "contributing_area": min(1,math.log1p(area/900)/math.log1p(1000)),
        "waterway_proximity": max(0,1-distance/250),
    }
    terrain = .4*factors["depression"]+.35*factors["contributing_area"]+.25*factors["waterway_proximity"]
    forcing = -math.expm1(-balance["residual_runoff_mm"]/100)
    return {"status":"available","score":round(100*terrain*forcing,3),
            "terrain_factors":factors,"rainfall_forcing":forcing,
            "model_version":"0.2-experimental",
            "real_world_validated":False,"mode":"hypothetical_exploratory_index",
            "limitations":"Uncalibrated weights and thresholds; not flood probability, water depth or road closure guidance."}
