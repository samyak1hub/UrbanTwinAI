"""Fetch a bounded OSM geography snapshot; run from repository root."""
import json
import pathlib
import urllib.parse
import urllib.request
import os
import tempfile
import time

QUERY = "[out:json][timeout:20];(way[\"highway\"~\"^(primary|secondary|tertiary|trunk|residential|unclassified|living_street|service)$\"](21.10,79.03,21.19,79.15);way[\"natural\"=\"water\"](21.10,79.03,21.19,79.15);way[\"leisure\"~\"^(park|garden|recreation_ground|pitch)$\"](21.10,79.03,21.19,79.15);way[\"landuse\"~\"^(forest|grass)$\"](21.10,79.03,21.19,79.15);way[\"natural\"=\"wood\"](21.10,79.03,21.19,79.15););out geom 2500;"
TARGET = pathlib.Path("frontend/public/data/nagpur-geography.json")
ENDPOINTS = ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter")

def fetch(query, allow_empty=False):
    errors = []
    for attempt in range(2):
        for endpoint in ENDPOINTS:
            try:
                request = urllib.request.Request(endpoint, data=urllib.parse.urlencode({"data": query}).encode(), headers={"User-Agent": "UrbanTwinAI geography snapshot generator", "Accept": "application/json"})
                with urllib.request.urlopen(request, timeout=60) as response:
                    data = json.load(response)
                if not isinstance(data, dict):
                    raise ValueError("Expected JSON object")
                elements = data.get("elements")
                if data.get("remark") or not isinstance(elements, list) or (not elements and not allow_empty) or len(elements) > 2500:
                    raise ValueError("Invalid or incomplete response")
                if not all(isinstance(e, dict) and e.get("type") == "way" and isinstance(e.get("id"), int) and isinstance(e.get("geometry"), list) for e in elements):
                    raise ValueError("Unexpected way geometry")
                return data
            except (OSError, ValueError, TypeError) as exc:
                errors.append(f"{endpoint}: {exc}")
                print(errors[-1], flush=True)
        if attempt == 0:
            time.sleep(5)
    raise RuntimeError("; ".join(errors))


def main():
    try:
        data = fetch(QUERY)
    except RuntimeError:
        print("Full-area request failed; trying four smaller areas.", flush=True)
        merged = {}
        for south, north in ((21.10, 21.145), (21.145, 21.19)):
            for west, east in ((79.03, 79.09), (79.09, 79.15)):
                query = QUERY.replace("21.10,79.03,21.19,79.15", f"{south},{west},{north},{east}")
                try:
                    tile = fetch(query, allow_empty=True)
                except RuntimeError as exc:
                    raise SystemExit(f"Snapshot failed for tile {south},{west}: {exc}") from exc
                for element in tile["elements"]:
                    merged[element["id"]] = element
        if not merged:
            raise SystemExit("Snapshot failed: no ways returned")
        data = {"version": 0.6, "generator": "UrbanTwinAI bounded OSM snapshot", "elements": list(merged.values())[:2500]}
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=TARGET.parent, delete=False, encoding="utf-8") as output:
        json.dump(data, output, separators=(",", ":"))
        temporary = output.name
    os.replace(temporary, TARGET)
    print(f"Saved {len(data['elements'])} OSM ways to {TARGET}; capped sample, not complete coverage.")


if __name__ == "__main__":
    main()
