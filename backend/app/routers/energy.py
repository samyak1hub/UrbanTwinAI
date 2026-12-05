import json
from pathlib import Path
from typing import Literal
from fastapi import APIRouter, HTTPException, Query, Response
from ai_engine.energy.weather import SolarWeatherService, WeatherUnavailable
from ai_engine.energy.balance import energy_balance

router = APIRouter(prefix="/energy", tags=["Energy Intelligence"])
weather_service = SolarWeatherService()

@router.get("/status")
def status():
    return {"status":"ready","hypothetical":True,"weather_source":"Open-Meteo",
            "utility_data_validated":False,"scenarios":["residential","commercial"]}

@router.get("/scenario")
def scenario(response: Response,
             capacity_kwp: float = Query(5, ge=.1, le=10000),
             performance_ratio: float = Query(.8, ge=.1, le=1),
             reference_kw: float = Query(5, ge=.1, le=10000),
             profile: Literal["residential","commercial"] = "residential",
             cooling_sensitivity: float = Query(.02, ge=0, le=.05)):
    response.headers["Cache-Control"] = "no-store"
    try:
        weather = weather_service.get()
    except WeatherUnavailable as exc:
        try:
            snapshot = Path(__file__).resolve().parents[3] / "ai_engine" / "energy" / "weather_snapshot.json"
            weather = json.loads(snapshot.read_text(encoding="utf-8"))
            if weather.get("mode") != "historical_forecast_replay":
                raise ValueError("Invalid replay mode")
            energy_balance(weather)
        except (OSError, ValueError, KeyError, TypeError) as replay_exc:
            raise HTTPException(503, "Weather source and replay unavailable",
                                headers={"Cache-Control":"no-store"}) from replay_exc
    else:
        weather = {**weather, "mode": weather.get("mode", "live_forecast")}
    result = energy_balance(weather, capacity_kwp, performance_ratio,
                            reference_kw, profile, cooling_sensitivity)
    return {"status":"ready","mode":weather["mode"],"weather":weather,"balance":result,
            "disclaimer":"Hypothetical horizontal PV and synthetic demand, not measured generation or utility load."}
