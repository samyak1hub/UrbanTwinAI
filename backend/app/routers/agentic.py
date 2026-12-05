from datetime import datetime, timezone
import logging
from fastapi import APIRouter, Query, Response
from ai_engine.agentic import adapters
from ai_engine.agentic.agents import run_agents

router = APIRouter(prefix="/api/v1/agentic", tags=["Research Agentic Intelligence"])
log = logging.getLogger(__name__)

def collect(loader, adapter, *args):
    try:
        return adapter(loader(), *args)
    except Exception:
        log.exception("Agentic module unavailable")
        return adapter({}, *args)

@router.get("/scenario")
def scenario(response: Response,
             traffic_scenario: str = Query("morning_rush", pattern="^(early_morning|morning_rush|afternoon|evening_rush|night|variable_demand)$"),
             minute: int = Query(60, ge=1, le=235),
             rainfall: float = Query(50, ge=0, le=300),
             duration_minutes: float = Query(120, gt=0, le=1440),
             runoff_coefficient: float = Query(.8, ge=0, le=1),
             drainage_mm_h: float = Query(10, ge=0, le=300)):
    from ai_engine.traffic.inference import predict_frame
    from backend.app.routers import flood, environment, energy
    now = datetime.now(timezone.utc)
    response.headers["Cache-Control"] = "no-store"
    observations = [
        collect(lambda: predict_frame(traffic_scenario, minute), adapters.traffic, now),
        collect(lambda: flood.scenario(rainfall, duration_minutes, runoff_coefficient, drainage_mm_h), adapters.flood, now),
        collect(environment.service.get, adapters.environment, now),
        collect(lambda: energy.scenario(Response(), 5, .8, 5, "residential", .02), adapters.energy),
        adapters.emergency({}, now),
    ]
    result = run_agents(observations)
    result["scenario"] = {"traffic": traffic_scenario, "minute": minute, "rainfall_mm_h": rainfall,
                          "duration_minutes": duration_minutes,
                          "runoff_coefficient": runoff_coefficient,
                          "drainage_mm_h": drainage_mm_h}
    result["evaluated_at"] = now.isoformat()
    return result


@router.get("/cascade")
def cascade(response: Response,
            origin: str = Query("flood", pattern="^(traffic|flood|environment|energy|emergency)$"),
            stress: float = Query(0.8, ge=0, le=1),
            transfer: float = Query(0.5, ge=0, le=1)):
    from ai_engine.agentic.cascade import simulate_cascade
    response.headers["Cache-Control"] = "no-store"
    return simulate_cascade(origin, stress, transfer)
