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
        raise HTTPException(503, "Weather source temporarily unavailable",
                            headers={"Retry-After":"60","Cache-Control":"no-store"}) from exc
    result = energy_balance(weather, capacity_kwp, performance_ratio,
                            reference_kw, profile, cooling_sensitivity)
    return {"status":"ready","weather":weather,"balance":result,
            "disclaimer":"Hypothetical horizontal PV and synthetic demand, not measured generation or utility load."}
