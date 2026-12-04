"""Hypothetical energy balance without storage or grid constraints."""
from datetime import datetime, timedelta
import math
from .solar import summarize_yield
from .demand import summarize_demand

def energy_balance(weather, capacity_kwp=5, performance_ratio=.8, reference_kw=5,
                   scenario="residential", cooling_sensitivity=.02):
    times = [datetime.fromisoformat(t) for t in weather["time"]]
    if len(times) != 24 or any(t.tzinfo is not None for t in times):
        raise ValueError("Expected 24 naive UTC timestamps")
    if weather["timezone"] != "UTC" or any(b-a != timedelta(hours=1) for a,b in zip(times,times[1:])):
        raise ValueError("Invalid UTC intervals")
    # Radiation timestamps mark interval ends. Approximate demand with
    # the local midpoint hour and temperature at the interval end.
    hours = [(t + timedelta(hours=5)).hour for t in times]
    solar = summarize_yield(weather["shortwave_radiation"],capacity_kwp,performance_ratio)
    demand = summarize_demand(hours,weather["temperature_2m"],reference_kw,scenario,cooling_sensitivity)
    rows = []
    for t,g,d in zip(times,solar["hourly_kwh"],demand["hourly_kwh"]):
        valid = g is not None and d is not None
        rows.append({"interval_end_utc":t.isoformat()+"Z","generation_kwh":g,"demand_kwh":d,
            "surplus_kwh":max(g-d,0) if valid else None,
            "deficit_kwh":max(d-g,0) if valid else None,
            "self_consumed_kwh":min(g,d) if valid else None})
    complete = solar["complete"] and demand["complete"]
    totals = {key:math.fsum(r[key] for r in rows) if complete else None
              for key in ("generation_kwh","demand_kwh","surplus_kwh","deficit_kwh","self_consumed_kwh")}
    return {"hypothetical":True,"complete":complete,"rows":rows,"totals":totals,
            "solar":solar,"demand":demand,"storage_modeled":False,
            "assumption":"Demand uses local interval midpoint hour and endpoint temperature; no battery or grid constraints."}
