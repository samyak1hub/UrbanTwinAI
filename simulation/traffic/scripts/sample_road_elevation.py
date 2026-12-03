"""Sample DSM along roads; values are not surveyed road elevations."""
import json
import math
import sys
from pathlib import Path
import numpy as np
import rasterio

def main():
    folder = Path(sys.argv[1])
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    features = json.loads(Path("frontend/public/data/traffic_roads.geojson").read_text())["features"]
    rows = {}
    with rasterio.open(folder / "nagpur-dem.tif") as dem:
        for f in features:
            coords = f["geometry"]["coordinates"]
            points = [coords[0]]
            distance = 0.0
            for a,b in zip(coords,coords[1:]):
                length = math.hypot((b[0]-a[0])*111195*math.cos(math.radians((a[1]+b[1])/2)),(b[1]-a[1])*111195)
                distance += length
                n = max(1,math.ceil(length/15))
                points.extend([[a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n] for i in range(1,n+1)])
            values = []
            for p in points:
                if not (dem.bounds.left <= p[0] < dem.bounds.right and dem.bounds.bottom < p[1] <= dem.bounds.top):
                    values.append(None)
                    continue
                v = next(dem.sample([p],masked=True))[0]
                values.append(float(v) if not np.ma.is_masked(v) and np.isfinite(v) else None)
            valid = [v for v in values if v is not None]
            edge = f["properties"]["edge_id"]
            assert edge not in rows
            rows[edge] = dict(sample_count=len(points),valid_samples=len(valid),minimum_m=round(min(valid),2) if valid else None,maximum_m=round(max(valid),2) if valid else None,mean_m=round(float(np.mean(valid)),2) if valid else None,variation_m=round(max(valid)-min(valid),2) if valid else None,endpoint_surface_gradient_pct=round(100*(values[-1]-values[0])/distance,2) if distance>=30 and values[0] is not None and values[-1] is not None else None)
    manifest = json.loads((folder/"manifest.json").read_text())
    report = dict(source=manifest,road_count=len(rows),roads_with_samples=sum(r["valid_samples"]>0 for r in rows.values()),fully_sampled_roads=sum(r["valid_samples"]==r["sample_count"] for r in rows.values()),limitations="DSM samples include buildings and vegetation. Endpoint gradient is approximate, not road grade. Sampling every 15 m does not increase native raster resolution.")
    (out/"road_elevation.json").write_text(json.dumps(rows,separators=(",",":")))
    (out/"manifest.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
if __name__ == "__main__":
    main()
