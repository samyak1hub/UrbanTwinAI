import io
import json
import unittest
from ai_engine.energy.weather import SolarWeatherService, WeatherUnavailable

class WeatherTests(unittest.TestCase):
    def setUp(self):
        self.now = 100
        self.calls = 0
        self.payload = {"utc_offset_seconds":0,"latitude":21.12,"longitude":79.11,
            "hourly_units":{"shortwave_radiation":"W/m²","temperature_2m":"°C"},
            "hourly":{"time":[f"2026-12-04T{h:02}:00" for h in range(24)],
                      "shortwave_radiation":[500]*24,"temperature_2m":[25]*24}}
        self.service = SolarWeatherService(self.open, lambda: self.now)

    def open(self, url, timeout):
        self.calls += 1
        self.assertEqual(timeout, 8)
        return io.BytesIO(json.dumps(self.payload).encode())

    def test_cache(self):
        self.assertTrue(self.service.get()["modeled"])
        self.service.get()
        self.assertEqual(self.calls, 1)
        self.now += 901
        self.service.get()
        self.assertEqual(self.calls, 2)

    def test_invalid_and_backoff(self):
        self.payload["hourly"]["shortwave_radiation"][0] = None
        with self.assertRaises(WeatherUnavailable):
            self.service.get()
        with self.assertRaises(WeatherUnavailable):
            self.service.get()
        self.assertEqual(self.calls, 1)
        self.now += 61
        self.payload["hourly"]["shortwave_radiation"][0] = 0
        self.assertEqual(self.service.get()["shortwave_radiation"][0], 0)

    def test_discontinuous(self):
        self.payload["hourly"]["time"][1] = self.payload["hourly"]["time"][0]
        with self.assertRaises(WeatherUnavailable):
            self.service.get()

    def test_wrong_units(self):
        self.payload["hourly_units"]["shortwave_radiation"] = "kW/m²"
        with self.assertRaises(WeatherUnavailable):
            self.service.get()

    def test_network_failure(self):
        def fail(*args, **kwargs):
            raise TimeoutError()
        with self.assertRaises(WeatherUnavailable):
            SolarWeatherService(fail).get()
