import io
import json
import math
import unittest
from unittest.mock import patch
from ai_engine.energy.weather import SolarWeatherService, WeatherUnavailable

class WeatherTests(unittest.TestCase):
    def setUp(self):
        self.location = {"latitude": 21.1458, "longitude": 79.0882}
        self.enterContext(patch("ai_engine.energy.weather.city", return_value=self.location))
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

    def test_grid_offsets_up_to_half_a_degree(self):
        for lat, lon, grid_lat, grid_lon in [
            (21.1458, 79.0882, 21.124779, 79.11585),
            (-64.48, -128.49, -63.98, -127.99),
            (0, -179.75, 0, 179.75),
            (89.5, 180, 90, -180),
            (-89.5, -180, -90, 180),
        ]:
            with self.subTest(grid=(grid_lat, grid_lon)):
                self.location.update(latitude=lat, longitude=lon)
                self.payload.update(latitude=grid_lat, longitude=grid_lon)
                result = SolarWeatherService(self.open).get()
                self.assertEqual(result["grid_coordinates"], [grid_lat, grid_lon])

    def test_wrong_city_or_out_of_bounds_grid(self):
        for lat, lon, grid_lat, grid_lon in [
            (21.1458, 79.0882, 26.62, 71.38),
            (0, 0, -0.500001, 0),
            (0, 0, 0, 0.500001),
            (0, -179.75, 0, math.nextafter(179.75, 0)),
            (90, 180, 90.01, 180),
            (-90, -180, -90, -180.01),
        ]:
            with self.subTest(grid=(grid_lat, grid_lon)):
                self.location.update(latitude=lat, longitude=lon)
                self.payload.update(latitude=grid_lat, longitude=grid_lon)
                with self.assertRaises(WeatherUnavailable):
                    SolarWeatherService(self.open).get()

    def test_missing_or_malformed_grid(self):
        self.location.update(latitude=1, longitude=1)
        self.payload.update(self.location)
        for axis in self.location:
            with self.subTest(missing=axis), patch.dict(self.payload):
                del self.payload[axis]
                with self.assertRaises(WeatherUnavailable):
                    SolarWeatherService(self.open).get()
            for value in (None, True, "1", math.nan, math.inf, -math.inf):
                with self.subTest(axis=axis, value=value), patch.dict(self.payload, {axis: value}):
                    with self.assertRaises(WeatherUnavailable):
                        SolarWeatherService(self.open).get()

    def test_wrong_grid_refresh_keeps_valid_forecast_until_retry(self):
        first = self.service.get()
        self.now += 900
        self.payload["longitude"] = 71.38
        self.payload["hourly"]["temperature_2m"][0] = 30
        self.assertEqual(self.service.get(), {**first, "mode": "cached_forecast"})
        self.payload["longitude"] = 79.11
        self.now += 59
        self.assertEqual(self.service.get(), {**first, "mode": "cached_forecast"})
        self.assertEqual(self.calls, 2)
        self.now += 1
        self.assertEqual(self.service.get()["temperature_2m"][0], 30)
        self.assertEqual(self.calls, 3)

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
