import { useEffect, useMemo, useState } from 'react'
import { MapContainer, TileLayer, Polyline, Popup, GeoJSON } from 'react-leaflet'
import type { GeoJsonObject } from 'geojson'
import type { RoadNetwork } from './TrafficMap'
import { roadLabel } from './roadLabel'
type Result = {road_id:string; score:number|null; terrain_factors?:Record<string,number>}
type Scenario = {roads:Result[]; available:number; mean_score:number|null; water_balance:{residual_runoff_mm:number}}
const color = (v:number|null|undefined) => v==null?'#777':v<20?'#16a34a':v<40?'#eab308':v<60?'#ea580c':'#dc2626'
export default function FloodMap(){
 const [network,setNetwork]=useState<RoadNetwork|null>(null)
 const [waterways,setWaterways]=useState<GeoJsonObject|null>(null)
 const [scenario,setScenario]=useState<Scenario|null>(null)
 const [rain,setRain]=useState(50)
 const [duration,setDuration]=useState(120)
 const [drain,setDrain]=useState(10)
 const [runoff,setRunoff]=useState(.8)
 const [showWater,setShowWater]=useState(true)
 const [error,setError]=useState('')
 const [dataError,setDataError]=useState('')
 const [loading,setLoading]=useState(true)
 const [selected,setSelected]=useState<string|null>(null)
 useEffect(()=>{
  const c=new AbortController()
  Promise.all(['/data/traffic_roads.geojson','/data/flood/waterways.geojson'].map(async url=>{const r=await fetch(url,{signal:c.signal});if(!r.ok)throw Error('Dataset unavailable');return r.json()})).then(([n,w])=>{if(!c.signal.aborted){setNetwork(n);setWaterways(w)}}).catch(()=>{if(!c.signal.aborted)setDataError('Map datasets unavailable. Refresh to retry.')})
  return ()=>c.abort()
 },[])
 useEffect(()=>{
  const c=new AbortController()
  const timer=setTimeout(async()=>{
   setLoading(true);setError('')
   try{
    const q=new URLSearchParams({intensity_mm_h:String(rain),duration_minutes:String(duration),drainage_mm_h:String(drain),runoff_coefficient:String(runoff)})
    const r=await fetch('/api/v1/flood/scenario?'+q,{signal:c.signal})
    if(!r.ok)throw Error('Scenario unavailable')
    const data=await r.json()
    if(!c.signal.aborted)setScenario(data)
   }catch{if(!c.signal.aborted){setError('Scenario unavailable. Change a control to retry.');setScenario(null)}}
   finally{if(!c.signal.aborted)setLoading(false)}
  },300)
  return ()=>{clearTimeout(timer);c.abort()}
 },[rain,duration,drain,runoff])
 const scores=useMemo(()=>new Map(scenario?.roads.map(r=>[r.road_id,r])),[scenario])
 const road=network?.features.find(f=>f.properties.edge_id===selected)
 const result=selected?scores.get(selected):undefined
 return <section id="flood" className="panel">
 <div className="panel-heading"><div><h2>Flood intelligence laboratory</h2><p>Hypothetical rainfall and terrain susceptibility · central Nagpur</p></div></div>
 <p>Experimental index, not flood probability, inundation depth or safe travel advice. No observed flood validation.</p>
 <div style={{display:'flex',flexWrap:'wrap',gap:20,margin:'16px 0'}}>
 {([{label:'Rainfall (mm/h)',value:rain,min:0,max:300,step:5,set:setRain},{label:'Duration (min)',value:duration,min:15,max:1440,step:15,set:setDuration},{label:'Drainage (mm/h)',value:drain,min:0,max:300,step:5,set:setDrain},{label:'Runoff coefficient',value:runoff,min:0,max:1,step:.05,set:setRunoff}]).map(c=><label key={c.label}>{c.label}: {c.value}<input style={{display:'block'}} type="range" min={c.min} max={c.max} step={c.step} value={c.value} onChange={e=>{setLoading(true);c.set(Number(e.target.value))}}/></label>)}
 </div>
 <p aria-live="polite">{loading?'Updating scenario…':scenario? `Residual runoff: ${scenario.water_balance.residual_runoff_mm.toFixed(2)} mm · Mean index: ${scenario.mean_score?.toFixed(2)??'Unavailable'} · ${scenario.available} available roads`:'Scenario unavailable'}</p>
 {(error||dataError)&&<p role="alert">{error} {dataError}</p>}
 <label><input type="checkbox" checked={showWater} onChange={e=>setShowWater(e.target.checked)}/> Show mapped waterways</label>
 <div style={{display:'flex',gap:12,flexWrap:'wrap',margin:'12px 0'}}>{[[0,'0–19'],[20,'20–39'],[40,'40–59'],[60,'60–100']].map(([v,l])=><span key={l}><span style={{color:color(Number(v))}}>●</span> {l}</span>)}<span>● Unavailable / updating</span></div>
 {network&&<MapContainer center={[21.1458,79.0882]} zoom={14} preferCanvas style={{height:520,width:'100%',background:'#152820'}}><TileLayer attribution="&copy; OpenStreetMap contributors" url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"/>{showWater&&waterways&&<GeoJSON data={waterways} style={{color:'#38bdf8',weight:3,opacity:.85}}/>}{network.features.filter(f=>f.geometry.coordinates.length>=2).map(f=>{const id=f.properties.edge_id;const v=loading?null:scores.get(id)?.score;return <Polyline key={id} positions={f.geometry.coordinates.map(([x,y])=>[y,x] as [number,number])} pathOptions={{color:color(v),weight:selected===id?7:3,opacity:.9}} eventHandlers={{click:()=>setSelected(id)}}><Popup>{roadLabel(f.properties)} · Index: {v??'Unavailable'}</Popup></Polyline>})}</MapContainer>}
 {road&&!loading&&<article style={{padding:16}}><h3>{roadLabel(road.properties)}</h3><p>Road ID: {selected} · Index: {result?.score??'Unavailable'}</p>{Object.entries(result?.terrain_factors??{}).map(([k,v])=><p key={k}>{k.replaceAll('_',' ')}: {v.toFixed(3)}</p>)}</article>}
 <p>Sources: Copernicus GLO-30 surface model and OpenStreetMap. Waterways may be incomplete; bridges and drainage infrastructure are not hydraulically modeled.</p>
 </section>
}
