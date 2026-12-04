import json
from pathlib import Path
import planetary_computer
from pystac_client import Client
import rasterio
from rasterio.windows import from_bounds
from ai_engine.satellite.landcover import summarize_landcover

def main():
    bounds=[78.95,21.02,79.23,21.28]
    c=Client.open("https://planetarycomputer.microsoft.com/api/stac/v1")
    item=planetary_computer.sign(c.get_collection("esa-worldcover").get_item("ESA_WorldCover_10m_2021_v200_N21E078"))
    features=[]
    with rasterio.open(item.assets["map"].href) as src:
        assert src.crs.to_epsg()==4326
        w=from_bounds(*bounds,transform=src.transform).round_offsets().round_lengths()
        assert 0<w.width<=4000 and 0<w.height<=4000
        data=src.read(1,window=w,masked=True)
        t=src.window_transform(w)
        summary=summarize_landcover(data)
        for y in range(0,data.shape[0],48):
            for x in range(0,data.shape[1],48):
                yy=min(y+48,data.shape[0]);xx=min(x+48,data.shape[1])
                cell=data[y:yy,x:xx]
                if not cell.count() or not (cell.compressed()!=0).any(): continue
                stats=summarize_landcover(cell)
                ring=[list(t*p) for p in [(x,y),(xx,y),(xx,yy),(x,yy),(x,y)]]
                features.append({"type":"Feature","geometry":{"type":"Polygon","coordinates":[ring]},"properties":stats})
    assert features
    summary.update({"source":"ESA WorldCover 2021 v200 via Microsoft Planetary Computer","year":2021,"license":"CC BY 4.0","attribution":"Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium","license_url":"https://creativecommons.org/licenses/by/4.0/","scope":"Provisional wider study rectangle, not municipal boundary; historical land cover, not legal zoning","cell_size_pixels":48,"cell_count":len(features)})
    out=Path("wide-landcover-output");out.mkdir(exist_ok=True)
    (out/"wide_landcover_grid.geojson").write_text(json.dumps({"type":"FeatureCollection","metadata":summary,"features":features},allow_nan=False,separators=(",",":")))
    print(json.dumps(summary))
if __name__=="__main__":
    main()
