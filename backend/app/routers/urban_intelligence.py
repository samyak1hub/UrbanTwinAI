"""Illustrative cross-module scenario analysis; not an operational hazard forecast."""
from fastapi import APIRouter, Query

router = APIRouter(prefix="/api/v1/intelligence", tags=["Urban Intelligence"])

@router.get("/scenario")
def scenario(
    rainfall_mm_h: float = Query(0, ge=0, le=300),
    drainage_capacity_mm_h: float = Query(30, gt=0, le=300),
    exposed_road_fraction: float = Query(0.1, ge=0, le=1),
):
    excess = max(0.0, rainfall_mm_h - drainage_capacity_mm_h)
    stress = min(1.0, excess / drainage_capacity_mm_h)
    disruption = stress * exposed_road_fraction
    return {
        "mode": "hypothetical_simulation",
        "real_world_validated": False,
        "inputs": {
            "rainfall_mm_h": rainfall_mm_h,
            "drainage_capacity_mm_h": drainage_capacity_mm_h,
            "assumed_exposed_road_fraction": exposed_road_fraction,
        },
        "environment": {"rainfall_excess_mm_h": round(excess, 3)},
        "flood": {"illustrative_drainage_stress": round(stress, 4)},
        "mobility": {"illustrative_disruption_index": round(disruption, 4)},
        "response": {
            "recommendation": "Evaluate hypothetical road closures in SUMO" if disruption > 0 else "No disruption indicated by this scenario",
            "routing_executed": False,
        },
        "limitations": [
            "Inputs are user-defined assumptions, not live observations.",
            "No terrain, hydrology, road-level exposure or emergency routing model is applied.",
            "Indices are illustrative, not probabilities or forecasts.",
            "Not suitable for real-world emergency decisions.",
        ],
    }
