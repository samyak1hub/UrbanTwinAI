import { useEffect, useState } from 'react'
import { MapContainer, TileLayer, GeoJSON } from 'react-leaflet'
import type { FeatureCollection } from 'geojson'

type HeatGrid = FeatureCollection & { metadata: { mean_c:number; min_c:number; max_c:number; p90_c:number; acquisition_utc:string; source:string; scope:string } }
const heatColor = (v:number) => v < 27 ? '#2563eb' : v < 29 ? '#65a5c8' : v < 31 ? '#eab308' : v < 33 ? '#f97316' : '#b91c1c'
export default function SatelliteHeat() {
  const [grid,setGrid] = useState<HeatGrid|null>(null)
  const [error,setError] = useState(false)
  useEffect(() => {
    const controller = new AbortController()
    fetch('/data/satellite/temperature_grid.geojson',{signal:controller.signal})
      .then(r=>{if(!r.ok) throw new Error('Unavailable');return r.json()})
      .then((g:HeatGrid)=>{if(!g.metadata || !Array.isArray(g.features)) throw new Error('Invalid grid');setGrid(g)})
      .catch(()=>{if(!controller.signal.aborted)setError(true)})
    return ()=>controller.abort()
  },[])
  return <div style={{marginTop:24}}>
    <h3>Land surface temperature</h3>
    {error && <p role="status">Thermal research data is not published yet.</p>}
    {!grid && !error && <p>Loading thermal grid...</p>}
    {grid && <>
      <div className="metrics">{[['Mean',grid.metadata.mean_c],['Minimum',grid.metadata.min_c],['Maximum',grid.metadata.max_c],['Hotspot threshold',grid.metadata.p90_c]].map(([label,v])=><article key={label}><p>{label}</p><h2>{Number(v).toFixed(2)} °C</h2></article>)}</div>
      <MapContainer center={[21.1458,79.0882]} zoom={13} scrollWheelZoom={false} style={{height:440,width:'100%'}}>
        <TileLayer attribution="&copy; OpenStreetMap contributors" url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"/>
        <GeoJSON data={grid} style={f=>({color:heatColor(Number(f?.properties?.mean_c)),weight:.5,fillOpacity:.75})} onEachFeature={(f,layer)=>{layer.bindPopup('Mean surface temperature: '+Number(f.properties.mean_c).toFixed(2)+' °C · Hotspot pixels: '+(Number(f.properties.hotspot_fraction)*100).toFixed(1)+'%')}}/>
      </MapContainer>
      <div style={{display:'flex',gap:12,flexWrap:'wrap',padding:'12px 0'}}>{[26,28,30,32,34].map((v,i)=><span key={v}><span style={{display:'inline-block',width:12,height:12,background:heatColor(v),marginRight:6}}/>{['Below 27','27 to 29','29 to 31','31 to 33','33 and above'][i]} °C</span>)}</div>
      <p>{grid.metadata.acquisition_utc.slice(0,10)} · {grid.metadata.source} · {grid.metadata.scope}</p>
      <p>Historical land surface temperature, not air temperature. Relative hotspots use the sample 90th percentile, not urban heat island intensity. Native thermal resolution 100 m; delivered raster 30 m.</p>
    </>}
  </div>
}
