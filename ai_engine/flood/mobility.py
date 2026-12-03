"""Scenario overlay only; no dynamic traffic redistribution or closure inference."""
import math

def couple(traffic, flood, maximum_speed_reduction):
    if not math.isfinite(maximum_speed_reduction) or not 0 <= maximum_speed_reduction <= .9:
        raise ValueError("Invalid speed reduction assumption")
    output = []
    for road in traffic:
        road_id = road["road_id"]
        speed = road.get("speed_kmh")
        score = flood.get(road_id)
        valid = (speed is not None and math.isfinite(speed) and speed >= 0
                 and score is not None and math.isfinite(score) and 0 <= score <= 100)
        reduction = maximum_speed_reduction * score / 100 if valid else None
        output.append({"road_id":road_id,"baseline_speed_kmh":speed,
                       "susceptibility_index":score,
                       "assumed_speed_reduction_fraction":reduction,
                       "scenario_speed_kmh":round(speed*(1-reduction),4) if valid else None,
                       "status":"available" if valid else "unavailable"})
    return output
