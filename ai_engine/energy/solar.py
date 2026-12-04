"""Hypothetical horizontal PV yield, not measured generation."""
import math

def bounded(value, low, high, name):
    if type(value) not in (int, float) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f"Invalid {name}")
    return float(value)

def hourly_yield(irradiance_w_m2, capacity_kwp=5.0, performance_ratio=0.8):
    """Return kWh for the preceding one-hour interval; None means unavailable."""
    capacity = bounded(capacity_kwp, 0.1, 10000, "capacity")
    ratio = bounded(performance_ratio, 0.1, 1.0, "performance ratio")
    if irradiance_w_m2 is None:
        return None
    irradiance = bounded(irradiance_w_m2, 0, 1500, "irradiance")
    return capacity * irradiance / 1000 * ratio

def summarize_yield(irradiance_values, capacity_kwp=5.0, performance_ratio=0.8):
    if len(irradiance_values) != 24:
        raise ValueError("Expected 24 hourly intervals")
    values = [hourly_yield(v, capacity_kwp, performance_ratio) for v in irradiance_values]
    complete = all(v is not None for v in values)
    return {"hourly_kwh": values, "total_kwh": math.fsum(values) if complete else None,
            "complete": complete, "interval_hours": 1, "hypothetical": True,
            "capacity_kwp": capacity_kwp, "performance_ratio": performance_ratio,
            "orientation": "horizontal", "timestamp_semantics": "preceding_hour"}
