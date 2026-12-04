"""Offline prototype: calibrated NDVI for a bounded central Nagpur sample."""
import json
from pathlib import Path
from urllib.request import urlopen
import numpy as np
import planetary_computer as pc
import pystac
import rasterio
from rasterio.windows import Window, from_bounds
from rasterio.warp import transform, transform_bounds
from ai_engine.satellite.calibration import calibrate_reflectance
from ai_engine.satellite.alignment import align_classification
from ai_engine.satellite.ndvi import calculate_ndvi, summarize_ndvi

SCENE = "S2C_MSIL2A_20261203T051201_R019_T44QKJ_20261203T081407"
ENDPOINT = "https://planetarycomputer.microsoft.com/api/stac/v1/collections/sentinel-2-l2a/items/"
def main():
    with urlopen(ENDPOINT + SCENE, timeout=30) as response:
        item = pc.sign(pystac.Item.from_dict(json.load(response)))
    assert item.properties["s2:processing_baseline"] == "05.13"
    with rasterio.open(item.assets["B04"].href) as red:
        x,y = transform("EPSG:4326", red.crs,[79.0882],[21.1458])
        row,col = red.index(x[0],y[0])
        window = Window(col-256,row-256,512,512)
        assert window.col_off >= 0 and window.row_off >= 0
        assert window.col_off+512 <= red.width and window.row_off+512 <= red.height
        grid = red.window_transform(window)
        crs = red.crs
        bounds = red.window_bounds(window)
        raw_red = red.read(1,window=window,masked=True)
        with rasterio.open(item.assets["B08"].href) as nir:
            assert nir.crs == crs and nir.transform == red.transform and nir.shape == red.shape
            raw_nir = nir.read(1,window=window,masked=True)
    with rasterio.open(item.assets["SCL"].href) as scl:
        extent = transform_bounds(crs,scl.crs,*bounds)
        w = from_bounds(*extent,transform=scl.transform)
        import math
        left,top = math.floor(w.col_off),math.floor(w.row_off)
        sw = Window(left,top,math.ceil(w.col_off+w.width)-left,math.ceil(w.row_off+w.height)-top)
        mask = align_classification(scl.read(1,window=sw,masked=True),scl.window_transform(sw),scl.crs,raw_red.shape,grid,crs)
    # Scene-specific product metadata coefficients. Provider encoding is
    # provisionally treated as original DN; independent JP2 comparison pending.
    ndvi = calculate_ndvi(calibrate_reflectance(raw_red,10000,-1000),calibrate_reflectance(raw_nir,10000,-1000),mask)
    summary = summarize_ndvi(ndvi)
    summary.update(scene=SCENE, acquisition_utc=item.properties["datetime"], source="Copernicus Sentinel-2 via Microsoft Planetary Computer", resolution_m=10, bounds_wgs84=transform_bounds(crs,"EPSG:4326",*bounds), calibration={"quantification":10000,"offset":-1000,"encoding_independently_verified":False}, scope="5.12 km square central Nagpur sample; not citywide")
    out = Path("satellite-output")
    out.mkdir(exist_ok=True)
    with rasterio.open(out/"ndvi.tif","w",driver="GTiff",height=512,width=512,count=1,dtype="float32",crs=crs,transform=grid,nodata=-9999,compress="deflate") as dst:
        dst.write(np.where(np.isfinite(ndvi),ndvi,-9999).astype("float32"),1)
    (out/"summary.json").write_text(json.dumps(summary,indent=2))
    print("NDVI_SUMMARY="+json.dumps(summary))
if __name__ == "__main__":
    main()
