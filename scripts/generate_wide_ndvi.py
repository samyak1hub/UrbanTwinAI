"""Research-only two-date NDVI mosaic on a common 40 m UTM grid."""
import json
from pathlib import Path
from urllib.request import urlopen
import numpy as np
import planetary_computer as pc
import pystac
from rasterio import open as rio_open
from rasterio.transform import from_origin
from rasterio.warp import transform_bounds, reproject, Resampling
from ai_engine.satellite.ndvi import calculate_ndvi
from ai_engine.satellite.calibration import calibrate_reflectance

SCENES = [
["S2B_MSIL2A_20251203T051059_R019_T44QKJ_20251203T071459","S2B_MSIL2A_20251203T051059_R019_T44QLJ_20251203T071459"],
["S2C_MSIL2A_20261203T051201_R019_T44QKJ_20261203T081407","S2C_MSIL2A_20261203T051201_R019_T44QLJ_20261203T081407"]]
CRS="EPSG:32644"
BBOX=[78.95,21.02,79.23,21.28]
def main():
    import math
    x,y,X,Y=transform_bounds("EPSG:4326",CRS,*BBOX)
    shape=(math.ceil((Y-y)/40),math.ceil((X-x)/40))
    grid=from_origin(x,Y,40,40)
    mosaics=[]
    for scenes in SCENES:
        mosaic=np.full(shape,np.nan)
        for scene in scenes:
            with urlopen("https://planetarycomputer.microsoft.com/api/stac/v1/collections/sentinel-2-l2a/items/"+scene,timeout=60) as response:
                item=pc.sign(pystac.Item.from_dict(json.load(response)))
            arrays=[]
            for band in ["B04","B08","SCL"]:
                dst=np.zeros(shape,dtype=np.uint16)
                with rio_open(item.assets[band].href) as src:
                    import rasterio
                    reproject(rasterio.band(src,1),dst,src_nodata=0,dst_nodata=0,dst_transform=grid,dst_crs=CRS,resampling=Resampling.nearest)
                arrays.append(dst)
            ndvi=calculate_ndvi(calibrate_reflectance(arrays[0],10000,-1000),calibrate_reflectance(arrays[1],10000,-1000),arrays[2])
            take=~np.isfinite(mosaic)&np.isfinite(ndvi)
            mosaic[take]=ndvi[take]
        mosaics.append(mosaic)
    old,new=mosaics
    valid=np.isfinite(old)&np.isfinite(new)
    assert valid.any()
    out=Path("wide-satellite-output");out.mkdir(exist_ok=True)
    for name,arr in [("ndvi_2025",old),("ndvi_2026",new),("change",np.where(valid,new-old,np.nan))]:
        with rio_open(out/(name+".tif"),"w",driver="GTiff",height=shape[0],width=shape[1],count=1,dtype="float32",crs=CRS,transform=grid,nodata=-9999,compress="deflate") as dst:
            dst.write(np.where(np.isfinite(arr),arr,-9999).astype("float32"),1)
    summary={"scenes":SCENES,"bounds":BBOX,"resolution_m":40,"sampling":"nearest neighbor, not area averaged","scope":"provisional study rectangle, not municipal boundary","calibration":"provisional -1000 offset; independent verification pending","paired_valid_fraction":float(valid.mean()),"mean_change":float((new[valid]-old[valid]).mean()),"valid_fraction_by_date":[float(np.isfinite(a).mean()) for a in mosaics]}
    (out/"summary.json").write_text(json.dumps(summary,indent=2))
    print(summary)
if __name__=="__main__":
    main()
