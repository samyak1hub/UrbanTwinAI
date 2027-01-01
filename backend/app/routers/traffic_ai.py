from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import Response
import logging

from ai_engine.traffic.monitoring import monitor
from ai_engine.traffic.inference import (
    model_status,
    model_performance,
    replay_manifest,
    predict_frame,
    predict_frame_json
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/traffic/ai",
    tags=["Traffic AI"]
)


def execute(function, *args, **kwargs):

    try:
        return function(*args, **kwargs)

    except ValueError as exc:

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    except Exception as exc:

        logger.exception(
            "Traffic AI service failure"
        )

        raise HTTPException(
            status_code=503,
            detail="Traffic AI service unavailable"
        ) from exc


@router.get("/status")
def status():

    return execute(model_status)


@router.get("/performance")
def performance():

    return execute(model_performance)


@router.get("/scenarios")
def scenarios():

    manifest = execute(replay_manifest)

    return {
        "data_source": manifest["source"],
        "simulation_seed": manifest["seed"],
        "prediction_horizon_minutes": 5,
        "real_time_traffic": False,
        "scenarios": [
            {
                "id": item["scenario"],
                "name": item["scenario"]
                    .replace("_", " ").title(),
                "records": item["records"],
                "unique_roads": item["unique_roads"],
                "first_minute": item["first_minute"],
                "last_minute": item["last_minute"],
                "last_forecast_minute":
                    item["last_minute"] - 5,
                "available_minutes":
                    item["available_minutes"]
            }
            for item in manifest["scenarios"]
        ]
    }


@router.get("/forecast")
def forecast(
    scenario: str = Query("morning_rush"),
    minute: int = Query(60, ge=1, le=240)
):

    payload = execute(
        predict_frame_json,
        scenario,
        minute
    )

    return Response(
        content=payload,
        media_type="application/json"
    )


@router.get("/road")
def road_forecast(
    road_id: str = Query(..., min_length=1),
    scenario: str = Query("morning_rush"),
    minute: int = Query(60, ge=1, le=240)
):

    return execute(
        predict_frame,
        scenario,
        minute,
        road_id
    )


@router.get("/explain/global")
def explain_global(response: Response):
    from ai_engine.traffic.explainability import global_importance
    response.headers["Cache-Control"] = "no-store"
    return execute(global_importance)


@router.get("/explain/road")
def explain_local(
    response: Response,
    road_id: str = Query(..., min_length=1, max_length=128),
    scenario: str = Query("morning_rush", max_length=64),
    minute: int = Query(60, ge=1, le=240),
):
    from ai_engine.traffic.local_explainability import explain_road
    response.headers["Cache-Control"] = "no-store"
    return execute(explain_road, scenario, minute, road_id)


if monitor is not None:
    @router.get("/monitoring")
    def monitoring():
        """Process-local aggregates for computed full frames only."""
        return monitor.snapshot()
