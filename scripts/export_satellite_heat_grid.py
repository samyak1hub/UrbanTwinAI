import json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.warp import transform

root=Path("satellite-heat-output")
summary=json.loads((root/"summary.json").read_text())
features=[]
with rasterio.open(root/"temperature.tif") as src:
    values=src.read(1)
    for row in range(0,src.height,7):
        for col in range(0,src.width,7):
            r,c=min(row+7,src.height),min(col+7,src.width)
            cell=values[row:r,col:c]
            valid=cell[np.isfinite(cell)]
            if not valid.size:
                continue
            corners=[src.transform*p for p in [(col,row),(c,row),(c,r),(col,r),(col,row)]]
            xs,ys=transform(src.crs,"EPSG:4326",*[list(v) for v in zip(*corners)])
            features.append({"type":"Feature","geometry":{"type":"Polygon","coordinates":[list(map(list,zip(xs,ys)))]},"properties":{"mean_c":round(float(valid.mean()),3),"valid_fraction":float(valid.size/cell.size),"hotspot_fraction":float(np.mean(valid>=summary["p90_c"]))}})
assert features
summary["nominal_cell_size_m"]=210
summary["cell_count"]=len(features)
(root/"temperature_grid.geojson").write_text(json.dumps({"type":"FeatureCollection","metadata":summary,"features":features},separators=(",",":"),allow_nan=False))
print("Validated heat grid cells:",len(features))
