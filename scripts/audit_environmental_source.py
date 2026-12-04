"""Opt-in live provider audit; no production dependency or stored credentials."""
import json
import math
from datetime import datetime, timezone
from urllib.parse import urlencode
from urllib.request import urlopen

FIELDS = ('pm2_5', 'pm10', 'carbon_monoxide', 'nitrogen_dioxide', 'sulphur_dioxide', 'ozone')

def main():
    params = dict(latitude=21.1458, longitude=79.0882, hourly=','.join(FIELDS), domains='cams_global', timezone='GMT', forecast_days=1)
    url = 'https://air-quality-api.open-meteo.com/v1/air-quality?' + urlencode(params)
    with urlopen(url, timeout=30) as response:
        data = json.load(response)
    hourly = data['hourly']
    times = [datetime.fromisoformat(t) for t in hourly['time']]
    if not times or any(b <= a for a, b in zip(times, times[1:])):
        raise ValueError('Invalid timestamp ordering')
    report = {'retrieved_at': datetime.now(timezone.utc).isoformat(), 'source': 'Open-Meteo / CAMS global modeled concentrations', 'latitude': data['latitude'], 'longitude': data['longitude'], 'valid_time_start': hourly['time'][0], 'valid_time_end': hourly['time'][-1], 'fields': {}}
    if data['utc_offset_seconds'] != 0 or abs(data['latitude']-21.1458)>0.5 or abs(data['longitude']-79.0882)>0.5:
        raise ValueError('Unexpected location or timezone')
    for field in FIELDS:
        values = hourly[field]
        unit = data['hourly_units'][field]
        if unit != 'μg/m³' or len(values) != len(times):
            raise ValueError(f'Unexpected units or length: {field}')
        valid = [v for v in values if v is not None]
        if not valid or any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0 for v in valid):
            raise ValueError(f'Invalid concentrations: {field}')
        report['fields'][field] = dict(unit=unit, available=len(valid), missing=len(values)-len(valid))
    print(json.dumps(report, indent=2))

if __name__ == '__main__':
    main()
