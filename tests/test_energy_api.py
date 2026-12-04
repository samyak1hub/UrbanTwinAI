from unittest.mock import patch
import unittest
from fastapi.testclient import TestClient
from backend.app.main import app
from ai_engine.energy.weather import WeatherUnavailable

class EnergyAPITests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
    def test_status(self):
        r = self.client.get("/api/v1/energy/status")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["hypothetical"])
    def test_scenario(self):
        weather = {"timezone":"UTC","time":[f"2026-12-04T{h:02}:00" for h in range(24)],
                   "shortwave_radiation":[500]*24,"temperature_2m":[26]*24}
        with patch("backend.app.routers.energy.weather_service.get", return_value=weather):
            r = self.client.get("/api/v1/energy/scenario?capacity_kwp=10&profile=commercial")
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.json()["mode"],"live_forecast")
        self.assertEqual(r.headers["Cache-Control"],"no-store")
        self.assertAlmostEqual(r.json()["balance"]["totals"]["generation_kwh"],96)
    def test_invalid(self):
        for query in ["capacity_kwp=0","profile=unknown","performance_ratio=2","cooling_sensitivity=0.1"]:
            self.assertEqual(self.client.get("/api/v1/energy/scenario?"+query).status_code,422)
    def test_unavailable(self):
        with patch("backend.app.routers.energy.weather_service.get",side_effect=WeatherUnavailable()):
            r=self.client.get("/api/v1/energy/scenario")
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.json()["mode"],"historical_forecast_replay")
        self.assertEqual(len(r.json()["balance"]["rows"]),24)
    def test_missing_snapshot(self):
        with patch("backend.app.routers.energy.weather_service.get",side_effect=WeatherUnavailable()), patch("backend.app.routers.energy.Path.read_text",side_effect=OSError("missing")):
            r=self.client.get("/api/v1/energy/scenario")
        self.assertEqual(r.status_code,503)
