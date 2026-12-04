"""Synthetic demand scenarios, not utility measurements."""
from .solar import bounded
import math

PROFILES = {
    "residential": (0.45,0.4,0.35,0.35,0.4,0.55,0.75,0.85,0.7,0.6,0.55,0.55,0.6,0.6,0.65,0.65,0.7,0.85,1,1,0.95,0.85,0.7,0.55),
    "commercial": (0.2,0.2,0.2,0.2,0.2,0.25,0.35,0.55,0.8,0.95,1,1,1,1,1,0.95,0.9,0.8,0.6,0.45,0.35,0.3,0.25,0.2),
}

def hourly_demand(local_hour, temperature_c, reference_kw=5, scenario="residential", cooling_sensitivity=0.02):
    if type(local_hour) is not int or not 0 <= local_hour <= 23:
        raise ValueError("Invalid local hour")
    if scenario not in PROFILES:
        raise ValueError("Invalid scenario")
    reference = bounded(reference_kw, 0.1, 10000, "reference load")
    sensitivity = bounded(cooling_sensitivity, 0, 0.05, "cooling sensitivity")
    if temperature_c is None:
        return None
    temperature = bounded(temperature_c, -50, 65, "temperature")
    base = reference * PROFILES[scenario][local_hour]
    return base * (1 + sensitivity * max(0, temperature - 26))

def summarize_demand(local_hours, temperatures_c, reference_kw=5, scenario="residential", cooling_sensitivity=0.02):
    if len(local_hours) != 24 or len(temperatures_c) != 24:
        raise ValueError("Expected 24 hourly intervals")
    if any(b != (a+1)%24 for a,b in zip(local_hours,local_hours[1:])):
        raise ValueError("Nonconsecutive hours")
    values = [hourly_demand(h,t,reference_kw,scenario,cooling_sensitivity) for h,t in zip(local_hours,temperatures_c)]
    complete = all(v is not None for v in values)
    return {"hourly_kwh":values,"total_kwh":math.fsum(values) if complete else None,
            "complete":complete,"hypothetical":True,"scenario":scenario,
            "reference_kw":reference_kw,"cooling_sensitivity_per_c":cooling_sensitivity,
            "cooling_threshold_c":26,"interval_hours":1}
