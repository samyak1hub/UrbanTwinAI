"""Fetch a bounded OSM geography snapshot; run from repository root."""
import json
import pathlib
import urllib.parse
import urllib.request
import os
import tempfile

QUERY = "[out:json][timeout:20];(way[\"highway\"~\"^(primary|secondary|tertiary|trunk|residential|unclassified|living_street|service)$\"](21.10,79.03,21.19,79.15);way[\"natural\"=\"water\"](21.10,79.03,21.19,79.15);way[\"leisure\"~\"^(park|garden|recreation_ground|pitch)$\"](21.10,79.03,21.19,79.15);way[\"landuse\"~\"^(forest|grass)$\"](21.10,79.03,21.19,79.15);way[\"natural\"=\"wood\"](21.10,79.03,21.19,79.15););out geom 2500;"
TARGET = pathlib.Path("frontend/public/data/nagpur-geography.json")
ENDPOINTS = ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter")

def main():
    errors = []
    for endpoint in ENDPOINTS:
        try:
            request = urllib.request.Request(endpoint, data=urllib.parse.urlencode({"data": QUERY}).encode(), headers={"User-Agent": "UrbanTwinAI geography snapshot generator"})
            with urllib.request.urlopen(request, timeout=90) as response:
                data = json.load(response)
            elements = data.get("elements")
            if data.get("remark") or not isinstance(elements, list) or not elements or len(elements) > 2500:
                raise ValueError("Invalid or incomplete response")
            if not all(isinstance(e, dict) and e.get("type") == "way" and isinstance(e.get("geometry"), list) for e in elements):
                raise ValueError("Unexpected way geometry")
        except (OSError, ValueError, TypeError) as exc:
            errors.append(str(exc))
            continue
        TARGET.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(mode="w", dir=TARGET.parent, delete=False, encoding="utf-8") as output:
            json.dump(data, output, separators=(",", ":"))
            temporary = output.name
        os.replace(temporary, TARGET)
        print(f"Saved {len(elements)} OSM ways to {TARGET}; capped sample, not complete coverage.")
        return
    raise SystemExit("Snapshot failed: " + "; ".join(errors))

if __name__ == "__main__":
    main()
