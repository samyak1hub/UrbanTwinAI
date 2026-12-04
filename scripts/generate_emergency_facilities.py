"""Generate an attributed OSM facility snapshot; never replace it on failed retrieval."""
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

QUERY = '[out:json][timeout:60];nwr["amenity"~"^(hospital|police|fire_station)$"](20.99,78.94,21.30,79.25);out center;'
KINDS = {"hospital", "police", "fire_station"}
TARGET = Path(__file__).resolve().parents[1] / "frontend/public/data/emergency/facilities.json"

def main():
    request = Request("https://overpass-api.de/api/interpreter",
                      data=urlencode({"data": QUERY}).encode(),
                      headers={"User-Agent": "UrbanTwinAI research snapshot generator"})
    with urlopen(request, timeout=90) as response:
        data = json.load(response)
    if data.get("remark"):
        raise RuntimeError("Overpass returned an incomplete response")
    rows = {}
    for e in data["elements"]:
        kind = e.get("tags", {}).get("amenity")
        point = e.get("center", e)
        lat, lon = point.get("lat"), point.get("lon")
        if kind not in KINDS or not isinstance(lat, (int, float)) or not isinstance(lon, (int, float)):
            continue
        if not (math.isfinite(lat) and math.isfinite(lon) and 20.99 <= lat <= 21.30 and 78.94 <= lon <= 79.25):
            continue
        key = f"{e['type']}:{e['id']}"
        rows[key] = dict(id=key, kind=kind, lat=lat, lon=lon,
                         name=e.get("tags", {}).get("name") or "Unnamed " + kind.replace("_", " "))
    if {r["kind"] for r in rows.values()} != KINDS:
        raise RuntimeError("Missing facility categories; snapshot not replaced")
    payload = dict(rows=list(rows.values()), at=datetime.now(timezone.utc).isoformat(),
                   source="OpenStreetMap contributors via Overpass", license="ODbL",
                   attribution="https://www.openstreetmap.org/copyright",
                   operational_availability_verified=False)
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    temp = TARGET.with_suffix(".tmp")
    temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(TARGET)
    print(f"Saved {len(rows)} mapped facilities to {TARGET}")

if __name__ == "__main__":
    main()
