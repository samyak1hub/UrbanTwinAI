import { useEffect,useState } from 'react'
import { MapContainer,TileLayer,GeoJSON } from 'react-leaflet'
import type { FeatureCollection, Feature, Polygon } from 'geojson'
type Cell=Feature<Polygon>
type Grid=FeatureCollection<Polygon>
function contains(f:Cell,x:number,y:number){
  const r=f.geometry.coordinates[0];let inside=false
  for(let i=0,j=r.length-1;i<r.length;j=i++){
    const [a,b]=r[i], [c,d]=r[j]
    if((b>y)!==(d>y)&&x<(c-a)*(y-b)/(d-b)+a)inside=!inside
  }
  return inside
}
export default function SatelliteCombined(){
  const [grid,setGrid]=useState<Grid|null>(null)
  const [error,setError]=useState(false)
  useEffect(()=>{
    const controller=new AbortController()
    Promise.all(['ndvi','temperature','landcover'].map(async n=>{
      const r=await fetch('/data/satellite/'+n+'_grid.geojson',{signal:controller.signal})
      if(!r.ok)throw new Error('Unavailable')
      return await r.json() as Grid
    })).then(([ndvi,heat,land])=>{
      const features:Cell[]=[]
      for(const f of ndvi.features){
        const r=f.geometry.coordinates[0].slice(0,-1)
        const x=r.reduce((s,p)=>s+p[0],0)/r.length,y=r.reduce((s,p)=>s+p[1],0)/r.length
        const h=heat.features.find(g=>contains(g,x,y)),l=land.features.find(g=>contains(g,x,y))
        if(!h||!l)continue
        const n=Number(f.properties?.mean_ndvi),t=Number(h.properties?.mean_c)
        const built=Number(l.properties?.distribution?.find((d:{code:number})=>d.code===50)?.fraction??0)
        if(!Number.isFinite(n)||!Number.isFinite(t)||!Number.isFinite(built))continue
        features.push({...f,properties:{ndvi:n,temperature:t,built,priority:n<.3&&t>=31.07596028&&built>=.5}})
      }
      if(!features.length)throw new Error('No overlapping cells')
      setGrid({type:'FeatureCollection',features})
    }).catch(()=>{if(!controller.signal.aborted)setError(true)})
    return ()=>controller.abort()
  },[])
  return <div style={{marginTop:24}}>
    <h3>Cross-layer planning screen</h3>
    <p>Exploratory comparison of December 2026 vegetation, November 2026 surface temperature and 2021 land cover. Not a causal analysis or validated risk prediction.</p>
    {error&&<p role="alert">Combined satellite data unavailable.</p>}
    {!grid&&!error&&<p>Matching spatial cells...</p>}
    {grid&&<>
      <p>{grid.features.length} matched vegetation cells · {grid.features.filter(f=>f.properties?.priority).length} screening candidates</p>
      <MapContainer center={[21.1458,79.0882]} zoom={13} scrollWheelZoom={false} style={{height:440,width:'100%'}}>
        <TileLayer attribution="&copy; OpenStreetMap contributors" url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"/>
        <GeoJSON data={grid} style={f=>({color:f?.properties?.priority?'#dc2626':'#64748b',weight:.5,fillOpacity:f?.properties?.priority?.valueOf()? .8:.2})} onEachFeature={(f,l)=>{const p=f.properties;l.bindPopup('NDVI: '+Number(p.ndvi).toFixed(3)+' · Surface: '+Number(p.temperature).toFixed(2)+' °C · Historical built-up: '+(Number(p.built)*100).toFixed(1)+'%')}}/>
      </MapContainer>
      <p>Red: NDVI below 0.3, matched heat cell at or above 31.08 °C (sample pixel p90), historical built-up fraction at least 50%. Grey: other matched cells. Matches use vegetation-cell centers, not exact area-weighted overlap. Thresholds are exploratory and NDVI calibration remains provisional.</p>
    </>}
  </div>
}
