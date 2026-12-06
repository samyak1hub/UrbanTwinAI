"""Extract named public landmarks from a local OSM PBF."""
import argparse
import json
from pathlib import Path
import osmium
from shapely import wkb

AMENITIES = set("hospital clinic doctors pharmacy school college university kindergarten library marketplace police fire_station bus_station bank post_office townhall community_centre courthouse place_of_worship fuel parking".split())
def category(tags):
    for key, values in (
        ("amenity", AMENITIES),
        ("railway", {"station", "halt", "tram_stop"}),
        ("public_transport", {"station", "platform"}),
        ("leisure", {"park", "stadium", "sports_centre", "garden"}),
        ("tourism", {"museum", "attraction", "hotel", "gallery"}),
        ("shop", {"mall", "supermarket"}),
        ("historic", {"monument", "memorial", "fort"}),
    ):
        value = tags.get(key)
        if value in values:
            return value
    return None

class Landmarks(osmium.SimpleHandler):
    def __init__(self):
        super().__init__()
        self.records = {}
        self.factory = osmium.geom.WKBFactory()

    def add(self, tags, kind, oid, lon, lat):
        name = tags.get("name") or tags.get("name:en")
        cat = category(tags)
        if not name or not cat or not (78.95 <= lon <= 79.25 and 21 <= lat <= 21.30):
            return
        self.records[(kind, oid)] = {"type": "Feature", "geometry": {"type": "Point", "coordinates": [lon, lat]}, "properties": {"name": name, "category": cat, "osm_id": oid, "osm_type": kind}}

    def node(self, node):
        if node.location.valid():
            self.add(node.tags, "node", node.id, node.location.lon, node.location.lat)

    def area(self, area):
        if not category(area.tags) or not (area.tags.get("name") or area.tags.get("name:en")):
            return
        try:
            geom = wkb.loads(self.factory.create_multipolygon(area), hex=True)
            if geom.is_empty or not geom.is_valid:
                return
            point = geom.representative_point()
        except (RuntimeError, ValueError):
            return
        self.add(area.tags, "way" if area.from_way() else "relation", area.orig_id(), point.x, point.y)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pbf")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    handler = Landmarks()
    handler.apply_file(args.pbf, locations=True)
    features = sorted(handler.records.values(), key=lambda f: (f["properties"]["name"].casefold(), f["properties"]["osm_type"], f["properties"]["osm_id"]))
    if len(features) <= 379:
        raise RuntimeError("Expanded landmark coverage not established")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({"type": "FeatureCollection", "features": features}, ensure_ascii=False), encoding="utf8")
    print(f"Extracted {len(features)} named OSM landmark records")

if __name__ == "__main__":
    main()
