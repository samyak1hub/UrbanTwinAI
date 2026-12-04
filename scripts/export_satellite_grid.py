"""Export 200 m NDVI cells from generated native-resolution raster."""
import json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.windows import Window, bounds
from rasterio.warp import transform

def main():
    root = Path("satellite-output")
    summary = json.loads((root/"summary.json").read_text())
    features = []
    with rasterio.open(root/"ndvi.tif") as ds:
        for row in range(0,ds.height,20):
            for col in range(0,ds.width,20):
                w = Window(col,row,min(20,ds.width-col),min(20,ds.height-row))
                data = ds.read(1,window=w,masked=True)
                if not data.count():
                    continue
                left,bottom,right,top = bounds(w,ds.transform)
                xs,ys = transform(ds.crs,"EPSG:4326",[left,right,right,left,left],[bottom,bottom,top,top,bottom])
                features.append({"type":"Feature","geometry":{"type":"Polygon","coordinates":[list(map(list,zip(xs,ys)))]},"properties":{"mean_ndvi":round(float(data.mean()),4),"valid_fraction":float(data.count()/data.size)}})
    output = {"type":"FeatureCollection","features":features,"metadata":summary,"nominal_cell_size_m":200}
    (root/"ndvi_grid.geojson").write_text(json.dumps(output,separators=(",",":")))
    print("GIS_CELLS",len(features))
if __name__ == "__main__":
    main()
