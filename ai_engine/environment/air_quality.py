"""Nagpur modeled air quality, not station observations or Indian AQI."""
import copy
import json
import math
import threading
import time
from datetime import datetime, timezone
from urllib.parse import urlencode
from urllib.request import urlopen

FIELDS = ('pm2_5', 'pm10', 'carbon_monoxide', 'nitrogen_dioxide', 'sulphur_dioxide', 'ozone')
URL = 'https://air-quality-api.open-meteo.com/v1/air-quality?' + urlencode(dict(latitude=21.1458, longitude=79.0882, hourly=','.join(FIELDS), domains='cams_global', timezone='GMT', forecast_days=1))

class AirQualityService:
    def __init__(self, fetch=None, clock=time.monotonic):
        self.fetch = fetch or self._fetch
        self.clock = clock
        self.lock = threading.Lock()
        self.cached = None
        self.expires = 0

    @staticmethod
    def _fetch():
        with urlopen(URL, timeout=8) as response:
            raw = response.read(262145)
        if len(raw) > 262144:
            raise ValueError('Oversized response')
        return json.loads(raw)

    @staticmethod
    def normalize(data):
        lat, lon = float(data['latitude']), float(data['longitude'])
        if not math.isfinite(lat) or not math.isfinite(lon) or abs(lat-21.1458)>0.5 or abs(lon-79.0882)>0.5 or data['utc_offset_seconds'] != 0:
            raise ValueError('Invalid grid or timezone')
        hourly = data['hourly']
        times = [datetime.fromisoformat(t) for t in hourly['time']]
        if not 1 <= len(times) <= 48 or any(t.tzinfo is not None for t in times) or any(b <= a for a,b in zip(times,times[1:])):
            raise ValueError('Invalid timestamps')
        series = {}
        for field in FIELDS:
            values = hourly[field]
            if data['hourly_units'][field] != 'μg/m³' or len(values) != len(times):
                raise ValueError('Invalid units or length')
            if any(v is not None and (type(v) not in (int,float) or not math.isfinite(v) or v < 0) for v in values):
                raise ValueError('Invalid concentration')
            series[field] = values
        if not any(v is not None for values in series.values() for v in values):
            raise ValueError('No available concentrations')
        return dict(status='available', source='Open-Meteo / CAMS global', source_type='modeled', spatial_resolution_km=45, observed=False, retrieved_at=datetime.now(timezone.utc).isoformat(), model_initialized_at=None, latitude=lat, longitude=lon, unit='μg/m³', times=[t.replace(tzinfo=timezone.utc).isoformat() for t in times], pollutants=series)

    def get(self):
        with self.lock:
            if self.cached is not None and self.clock() < self.expires:
                return copy.deepcopy(self.cached)
            try:
                self.cached = self.normalize(self.fetch())
                self.expires = self.clock() + 900
            except (OSError, ValueError, TypeError, KeyError, OverflowError):
                self.cached = dict(status='unavailable', source='Open-Meteo / CAMS global', source_type='modeled', observed=False, pollutants={}, reason='Provider unavailable or invalid payload')
                self.expires = self.clock() + 60
            return copy.deepcopy(self.cached)
