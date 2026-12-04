import {useEffect,useState} from 'react'
import {MapContainer,TileLayer,GeoJSON} from 'react-leaflet'
import type {FeatureCollection} from 'geojson'
type Mode='ndvi_2025'|'ndvi_2026'|'change'|'mean_c'|'landcover'
type Grid=FeatureCollection & {metadata:{cell_count:number;mean_change:number;paired_valid_fraction:number}}
export default function WideSatellite(){
 const [grid,setGrid]=useState<Grid|null>(null)
 const [heat,setHeat]=useState<FeatureCollection|null>(null)
 useEffect(()=>{const c=new AbortController();fetch('/data/satellite/wide_temperature_grid.geojson',{signal:c.signal}).then(r=>{if(!r.ok)throw Error('Unavailable');return r.json()}).then(setHeat).catch(()=>{});return()=>c.abort()},[])
 const [land,setLand]=useState<FeatureCollection|null>(null)
 useEffect(()=>{const c=new AbortController();fetch('/data/satellite/wide_landcover_grid.geojson',{signal:c.signal}).then(r=>{if(!r.ok)throw Error('Unavailable');return r.json()}).then(setLand).catch(()=>{});return()=>c.abort()},[])
 const landColors:Record<number,string>={10:'#166534',20:'#a3a34b',30:'#86c65a',40:'#e5c65b',50:'#b4534b',60:'#bca58a',70:'#e5e7eb',80:'#2563eb',90:'#0d9488',95:'#115e59',100:'#b8b5a1'}
 const [mode,setMode]=useState<Mode>('change')
 const [opacity,setOpacity]=useState(.75)
 const [error,setError]=useState(false)
 useEffect(()=>{const c=new AbortController();fetch('/data/satellite/wide_grid.geojson',{signal:c.signal}).then(r=>{if(!r.ok)throw Error('Unavailable');return r.json()}).then(setGrid).catch(()=>{if(!c.signal.aborted)setError(true)});return()=>c.abort()},[])
 const color=(v:number)=>mode==='landcover'?(landColors[v]??'#9ca3af'):mode==='mean_c'?(v<25?'#2563eb':v<30?'#facc15':v<35?'#f97316':'#b91c1c'):mode==='change'?(v<-.1?'#b91c1c':v<-.03?'#f59e0b':v<=.03?'#d1d5db':v<=.1?'#86b96b':'#166534'):(v<.2?'#c6a66b':v<.4?'#a3c76b':v<.6?'#55984e':'#195b35')
 return <section style={{marginBottom:24}}><h3>Wider satellite workspace</h3>
 <p>December 3, 2025 and December 3, 2026 · 400 m vegetation display cells · provisional study rectangle</p>
 {error&&<p role="alert">Wider dataset unavailable.</p>}
 {!grid&&!error&&<p>Loading wider vegetation data...</p>}
 {grid&&<><div className="metrics"><article><p>Grid cells</p><h2>{grid.metadata.cell_count}</h2></article><article><p>Mean NDVI change</p><h2>{grid.metadata.mean_change.toFixed(4)}</h2></article><article><p>Paired valid samples</p><h2>{(grid.metadata.paired_valid_fraction*100).toFixed(3)}%</h2></article></div>
 <div style={{display:'flex',gap:16,flexWrap:'wrap',alignItems:'center',margin:'12px 0'}}><label>Layer <select value={mode} onChange={e=>setMode(e.target.value as Mode)}><option value="change">NDVI change</option><option value="ndvi_2025">2025 vegetation</option><option value="ndvi_2026">2026 vegetation</option><option value="mean_c" disabled={!heat}>Surface temperature</option><option value="landcover" disabled={!land}>Land cover (2021)</option></select></label><label>Opacity {Math.round(opacity*100)}% <input type="range" min="0.1" max="1" step=".05" value={opacity} onChange={e=>setOpacity(Number(e.target.value))}/></label><a href={mode==='landcover'?'/data/satellite/wide_landcover_grid.geojson':mode==='mean_c'?'/data/satellite/wide_temperature_grid.geojson':'/data/satellite/wide_grid.geojson'} download>Download GeoJSON</a></div>
 <MapContainer center={[21.15,79.09]} zoom={11} scrollWheelZoom={false} style={{height:560,width:'100%'}}><TileLayer attribution="&copy; OpenStreetMap contributors" url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"/><GeoJSON key={mode} data={mode==='landcover'&&land?land:mode==='mean_c'&&heat?heat:grid} style={f=>({color:color(Number(mode==='landcover'?(f?.properties?.dominant_codes?.length===1?f.properties.dominant_codes[0]:0):f?.properties?.[mode])),weight:.3,fillOpacity:opacity})} onEachFeature={(f,l)=>{const p=f.properties;l.bindPopup(mode==='landcover'?'Dominant land-cover codes: '+(p.dominant_codes??[]).map(Number).join(', '):mode==='mean_c'?'Surface temperature: '+Number(p.mean_c).toFixed(2)+' °C':'2025: '+Number(p.ndvi_2025).toFixed(3)+' · 2026: '+Number(p.ndvi_2026).toFixed(3)+' · Change: '+Number(p.change).toFixed(3))}}/></MapContainer>
 <p>{mode==='landcover'?'2021 ESA WorldCover: green trees and grass, yellow cropland, red built-up, blue water, grey ties. Historical classification, not zoning. CC BY 4.0; contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium.':mode==='mean_c'?'Blue: below 25 °C; yellow: 25–30 °C; orange: 30–35 °C; red: 35 °C and above. Landsat 9, November 19, 2026; surface temperature, not air temperature.':mode==='change'?'Red: below −0.1; orange: −0.1 to −0.03; grey: −0.03 to 0.03; light green: 0.03 to 0.1; dark green: above 0.1.':'Tan: below 0.2; light green: 0.2–0.4; green: 0.4–0.6; dark green: above 0.6.'}</p><p>Copernicus Sentinel-2 via Microsoft Planetary Computer. Nearest-neighbor 40 m samples; provisional calibration. NDVI change is not proof of vegetation loss or gain.</p></>}
 </section>
}
