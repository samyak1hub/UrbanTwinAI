"""Convert a locally downloaded Nagpur OSM PBF into viewport-sized GeoJSON tiles.
Requires osmium and shapely. Supply an extract clipped to the desired city boundary.
"""
import argparse
import json
import math
from pathlib import Path
import osmium
from shapely import wkb
from shapely.geometry import mapping

def tile(lon, lat, z):
    n = 2 ** z
    return int((lon + 180) / 360 * n), int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)

def height(tags):
    try:
        h = float(tags.get("height", "").removesuffix(" m"))
        if 0 < h <= 1000:
            return h, "OSM height"
    except ValueError:
        pass
    try:
        levels = float(tags.get("building:levels", ""))
        if 0 < levels <= 200:
            return levels * 3, "Estimated from OSM levels"
    except ValueError:
        pass
    return 6, "Default estimate"

class Buildings(osmium.SimpleHandler):
    def __init__(self, out, zoom):
        super().__init__()
        self.out, self.zoom = out, zoom
        self.factory = osmium.geom.WKBFactory()
        self.count = 0

    def area(self, area):
        if not area.tags.get("building") or area.tags.get("building") == "no":
            return
        try:
            geom = wkb.loads(self.factory.create_multipolygon(area), hex=True)
        except (RuntimeError, ValueError):
            return
        if geom.is_empty or not geom.is_valid:
            return
        h, source = height(area.tags)
        kind = "way" if area.from_way() else "relation"
        oid = area.orig_id()
        feature = {"type": "Feature", "geometry": mapping(geom), "properties": {
            "name": area.tags.get("name", "") or f"Unnamed building · {kind} {oid}",
            "building": area.tags.get("building"), "height": h, "height_source": source,
            "osm_id": oid, "osm_type": kind, "building_id": f"{kind}/{oid}"}}
        minx, miny, maxx, maxy = geom.bounds
        x0, y0 = tile(minx, maxy, self.zoom)
        x1, y1 = tile(maxx, miny, self.zoom)
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                with (self.out / f"{x}-{y}.jsonl").open("a", encoding="utf8") as f:
                    f.write(json.dumps(feature, ensure_ascii=False) + "\n")
        self.count += 1

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pbf", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--zoom", type=int, default=14, choices=range(12, 17))
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    handler = Buildings(args.output, args.zoom)
    handler.apply_file(str(args.pbf), locations=True)
    tiles = []
    for file in sorted(args.output.glob("*.jsonl")):
        features = [json.loads(line) for line in file.read_text(encoding="utf8").splitlines()]
        target = file.with_suffix(".geojson")
        target.write_text(json.dumps({"type":"FeatureCollection","features":features}, ensure_ascii=False), encoding="utf8")
        tiles.append(target.name)
        file.unlink()
    (args.output / "manifest.json").write_text(json.dumps({"zoom":args.zoom,"building_count":handler.count,"tiles":tiles,"attribution":"OpenStreetMap contributors, ODbL 1.0"}))
    print(f"{handler.count} buildings in {len(tiles)} tiles")

if __name__ == "__main__":
    main()
