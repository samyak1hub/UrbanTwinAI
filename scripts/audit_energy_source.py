import json
import math
from datetime import datetime, timedelta
from urllib.request import urlopen
from urllib.parse import urlencode

def main():
    params = dict(latitude=21.1458, longitude=79.0882, hourly="shortwave_radiation,temperature_2m", timezone="GMT", forecast_days=1)
    url = "https://api.open-meteo.com/v1/forecast?" + urlencode(params)
    with urlopen(url, timeout=15) as response:
        raw = response.read(262145)
    if len(raw) > 262144:
        raise ValueError("Response too large")
    data = json.loads(raw)
    hourly = data["hourly"]
    units = data["hourly_units"]
    assert units["shortwave_radiation"] == "W/m²"
    assert units["temperature_2m"] == "°C"
    times = [datetime.fromisoformat(t) for t in hourly["time"]]
    assert len(times) == 24
    assert all(b-a == timedelta(hours=1) for a,b in zip(times,times[1:]))
    for key, low, high in [("shortwave_radiation",0,1500),("temperature_2m",-50,65)]:
        values = hourly[key]
        assert len(values) == len(times)
        assert all(type(v) in (int,float) and math.isfinite(v) and low <= v <= high for v in values)
    print(json.dumps({"status":"passed","retrieved_utc":datetime.now(__import__("datetime").timezone.utc).isoformat(),"coordinates":[data["latitude"],data["longitude"]],"hours":len(times),"units":units,"radiation_range":[min(hourly["shortwave_radiation"]),max(hourly["shortwave_radiation"])]}, ensure_ascii=False))

if __name__ == "__main__":
    main()
