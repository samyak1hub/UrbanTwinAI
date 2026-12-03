"""Illustrative rainfall balance, not a hydraulic or flood forecast."""
import math

def rainfall_balance(intensity_mm_h: float, duration_minutes: float,
                     runoff_coefficient: float, drainage_mm_h: float) -> dict:
    values = (intensity_mm_h, duration_minutes, runoff_coefficient, drainage_mm_h)
    if not all(math.isfinite(v) for v in values):
        raise ValueError("Inputs must be finite")
    if not (0 <= intensity_mm_h <= 300 and 0 < duration_minutes <= 1440
            and 0 <= runoff_coefficient <= 1 and 0 <= drainage_mm_h <= 300):
        raise ValueError("Inputs outside scenario bounds")
    hours = duration_minutes / 60
    rainfall = intensity_mm_h * hours
    runoff = rainfall * runoff_coefficient
    removed = min(runoff, drainage_mm_h * hours)
    excess = max(0.0, runoff - removed)
    return {
        "rainfall_mm": rainfall,
        "assumed_runoff_mm": runoff,
        "assumed_drainage_removed_mm": removed,
        "residual_runoff_mm": excess,
        "residual_runoff_m3_per_hectare": excess * 10,
        "real_world_validated": False,
        "mode": "hypothetical_uniform_water_balance",
        "limitations": "Uniform constant rainfall, runoff coefficient and effective drainage are assumptions. No spatial routing, storage dynamics or flood depth prediction."
    }
