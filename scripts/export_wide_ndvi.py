import json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.warp import transform

def main():
    root=Path("wide-satellite-output")
    meta=json.loads((root/"summary.json").read_text())
    with rasterio.open(root/"ndvi_2025.tif") as a, rasterio.open(root/"ndvi_2026.tif") as b:
        assert a.shape==b.shape and a.transform==b.transform and a.crs==b.crs
        old=a.read(1,masked=True).filled(np.nan)
        new=b.read(1,masked=True).filled(np.nan)
        features=[]
        for r in range(0,a.height,10):
            for c in range(0,a.width,10):
                rr,cc=min(r+10,a.height),min(c+10,a.width)
                x,y=old[r:rr,c:cc],new[r:rr,c:cc]
                valid=np.isfinite(x)&np.isfinite(y)
                if not valid.any(): continue
                corners=[a.transform*p for p in [(c,r),(cc,r),(cc,rr),(c,rr),(c,r)]]
                lon,lat=transform(a.crs,"EPSG:4326",*[list(v) for v in zip(*corners)])
                p={"ndvi_2025":round(float(x[valid].mean()),4),"ndvi_2026":round(float(y[valid].mean()),4),"change":round(float((y[valid]-x[valid]).mean()),4),"paired_valid_fraction":round(float(valid.mean()),4)}
                features.append({"type":"Feature","geometry":{"type":"Polygon","coordinates":[[[round(i,6),round(j,6)] for i,j in zip(lon,lat)]]},"properties":p})
    assert features and all(-2<=f["properties"]["change"]<=2 for f in features)
    meta.update(cell_size_m=400,cell_count=len(features))
    (root/"wide_grid.geojson").write_text(json.dumps({"type":"FeatureCollection","metadata":meta,"features":features},separators=(",",":")))
    print("Exported",len(features),"cells")
if __name__=="__main__": main()
