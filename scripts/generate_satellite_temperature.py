import json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.warp import transform_bounds
from rasterio.windows import from_bounds, Window
from pystac_client import Client
import planetary_computer
from ai_engine.satellite.temperature import surface_temperature, summarize_temperature

scene = "LC09_L2SP_144045_20261119_02_T1"
bounds = [79.06320824654387,21.122410784695226,79.11308667986897,21.16920338766027]
client = Client.open("https://planetarycomputer.microsoft.com/api/stac/v1")
item = planetary_computer.sign(client.get_collection("landsat-c2-l2").get_item(scene))
asset = item.assets["lwir11"]
band = asset.extra_fields["raster:bands"][0]
assert band["scale"] == 0.00341802 and band["offset"] == 149
with rasterio.open(asset.href) as src, rasterio.open(item.assets["qa_pixel"].href) as qa:
    assert src.crs == qa.crs and src.transform == qa.transform and src.shape == qa.shape
    w = from_bounds(*transform_bounds("EPSG:4326",src.crs,*bounds),transform=src.transform)
    x,y = int(np.floor(w.col_off)),int(np.floor(w.row_off))
    window = Window(x,y,int(np.ceil(w.col_off+w.width))-x,int(np.ceil(w.row_off+w.height))-y)
    assert 0 < window.width <= 300 and 0 < window.height <= 300
    assert x >= 0 and y >= 0 and x+window.width <= src.width and y+window.height <= src.height
    temperature = surface_temperature(src.read(1,window=window,masked=True),qa.read(1,window=window,masked=True))
    profile = dict(driver="GTiff",height=int(window.height),width=int(window.width),count=1,dtype="float32",crs=src.crs,transform=src.window_transform(window),nodata=np.nan,compress="deflate")
    output = Path("satellite-heat-output")
    output.mkdir(exist_ok=True)
    with rasterio.open(output/"temperature.tif","w",**profile) as dst:
        dst.write(temperature.astype("float32"),1)
    summary = summarize_temperature(temperature)
    summary.update(scene=scene,acquisition_utc=item.datetime.isoformat(),source="USGS Landsat 9 via Microsoft Planetary Computer",native_thermal_resolution_m=100,delivered_resolution_m=30,scope="Bounding rectangle of central Nagpur vegetation sample; not citywide",hotspot_definition="At or above sample 90th percentile; not urban heat island intensity",temperature_type="land surface temperature, not air temperature")
    (output/"summary.json").write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary))
