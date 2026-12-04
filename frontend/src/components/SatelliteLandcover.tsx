import { useEffect, useState } from 'react'
import { MapContainer, TileLayer, GeoJSON } from 'react-leaflet'
import type { FeatureCollection } from 'geojson'

type Distribution = {code:number;label:string;pixels:number;fraction:number}
type LandGrid = FeatureCollection & {metadata:{distribution:Distribution[];year:number;source:string;scope:string;attribution:string;valid_fraction:number}}
const colors:Record<number,string> = {10:'#006400',20:'#ffbb22',30:'#ffff4c',40:'#f096ff',50:'#fa0000',60:'#b4b4b4',70:'#f0f0f0',80:'#0064c8',90:'#0096a0',95:'#00cf75',100:'#fae6a0'}
export default function SatelliteLandcover(){
  const [grid,setGrid]=useState<LandGrid|null>(null)
  const [error,setError]=useState(false)
  useEffect(()=>{
    const controller=new AbortController()
    fetch('/data/satellite/landcover_grid.geojson',{signal:controller.signal})
      .then(r=>{if(!r.ok)throw new Error('Unavailable');return r.json()})
      .then((g:LandGrid)=>{if(!Array.isArray(g.metadata?.distribution)||!Array.isArray(g.features))throw new Error('Invalid dataset');setGrid(g)})
      .catch(()=>{if(!controller.signal.aborted)setError(true)})
    return ()=>controller.abort()
  },[])
  return <div style={{marginTop:24}}>
    <h3>Historical land cover</h3>
    {error && <p role="status">Land-cover dataset unavailable.</p>}
    {!grid&&!error&&<p>Loading land cover...</p>}
    {grid&&<>
      <MapContainer center={[21.1458,79.0882]} zoom={13} scrollWheelZoom={false} style={{height:440,width:'100%'}}>
        <TileLayer attribution="&copy; OpenStreetMap contributors" url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"/>
        <GeoJSON data={grid} style={f=>({color:'#64748b',weight:.5,fillColor:f?.properties?.dominant_codes?.length===1?colors[f.properties.dominant_codes[0]]:'#64748b',fillOpacity:.75})}
          onEachFeature={(f,layer)=>{const node=document.createElement('div');node.textContent=(f.properties.distribution as Distribution[]).map(d=>d.label+': '+(d.fraction*100).toFixed(1)+'%').join(' · ');layer.bindPopup(node)}}/>
      </MapContainer>
      <div style={{display:'grid',gap:8,marginTop:12}}>{[...grid.metadata.distribution].sort((a,b)=>b.fraction-a.fraction).map(d=><div key={d.code}><span style={{display:'inline-block',width:12,height:12,background:colors[d.code],marginRight:8}}/>{d.label}: {(d.fraction*100).toFixed(2)}%<div style={{height:5,background:'#64748b33'}}><div style={{height:5,width:(d.fraction*100)+'%',background:colors[d.code]}}/></div></div>)}</div>
      <p>Grey cells indicate tied dominant classes. Percentages represent valid source pixels, not surveyed land area.</p>
      <p>{grid.metadata.year} · {grid.metadata.source} · {grid.metadata.scope}</p>
      <p>{grid.metadata.attribution} · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></p>
    </>}
  </div>
}
