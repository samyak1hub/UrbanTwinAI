import json
import urllib.request
import urllib.parse
from pathlib import Path

query = """
[out:json][timeout:90];
way["building"](21.135,79.075,21.155,79.100);
out geom;
"""

url = "https://overpass-api.de/api/interpreter"

request = urllib.request.Request(
    url,
    data=urllib.parse.urlencode(
        {"data": query}
    ).encode(),
    headers={"User-Agent": "UrbanTwinAI/0.2.0"}
)

print("Downloading Nagpur building footprints...")

with urllib.request.urlopen(request, timeout=120) as response:
    data = json.load(response)

features = []

for element in data.get("elements", []):
    geometry = element.get("geometry", [])
    tags = element.get("tags", {})

    coordinates = [
        [point["lon"], point["lat"]]
        for point in geometry
    ]

    if len(coordinates) < 4:
        continue

    if coordinates[0] != coordinates[-1]:
        continue

    height = 9.0
    height_source = "estimated default"

    try:
        raw_height = tags.get("height", "")
        if raw_height:
            value = float(raw_height.replace(" m", ""))
            if value > 0:
                height = value
                height_source = "OSM height tag"
    except ValueError:
        pass

    if height_source == "estimated default":
        try:
            levels = float(tags.get("building:levels", "0"))
            if levels > 0:
                height = levels * 3
                height_source = "estimated from OSM levels"
        except ValueError:
            pass

    features.append({
        "type": "Feature",
        "id": element["id"],
        "geometry": {
            "type": "Polygon",
            "coordinates": [coordinates]
        },
        "properties": {
            "osm_id": element["id"],
            "name": tags.get("name", "Unnamed building"),
            "building": tags.get("building", "yes"),
            "height": height,
            "height_source": height_source
        }
    })

if not features:
    raise RuntimeError("No building footprints received")

geojson = {
    "type": "FeatureCollection",
    "features": features
}

output = Path("frontend/public/data/nagpur_buildings.geojson")

output.write_text(
    json.dumps(geojson),
    encoding="utf-8"
)

print(f"Buildings downloaded: {len(features)}")
print(f"Saved to: {output}")
print(f"File size: {output.stat().st_size / 1024:.2f} KB")
print("Source: OpenStreetMap contributors")
