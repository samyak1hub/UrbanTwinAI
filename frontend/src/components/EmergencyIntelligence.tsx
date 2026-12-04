import {useState} from 'react'
import {MapContainer,TileLayer,CircleMarker,Popup,useMapEvents} from 'react-leaflet'
type Facility={id:string;name:string;kind:string;lat:number;lon:number}
type Incident={id:number;kind:string;severity:string;lat:number;lon:number;status:'Open'|'Resolved'}
function Pick({onPick}:{onPick:(lat:number,lon:number)=>void}){
 useMapEvents({click:e=>onPick(e.latlng.lat,e.latlng.lng)})
 return null
}
export default function EmergencyIntelligence(){
 const [facilities,setFacilities]=useState<Facility[]>([])
 const [facilityStatus,setFacilityStatus]=useState('Not loaded')
 const [filter,setFilter]=useState('All')
 async function loadFacilities(){
  setFacilityStatus('Loading OpenStreetMap facilities...')
  try{
   const query='[out:json][timeout:25];nwr["amenity"~"^(hospital|police|fire_station)$"](20.99,78.94,21.30,79.25);out center;'
   const res=await fetch('https://overpass-api.de/api/interpreter',{method:'POST',body:new URLSearchParams({data:query})})
   if(!res.ok)throw Error('Source unavailable')
   const data=await res.json() as {elements:{type:string;id:number;lat?:number;lon?:number;center?:{lat:number;lon:number};tags?:Record<string,string>}[]}
   const rows:Facility[]=data.elements.flatMap(e=>{
    const lat=e.lat??e.center?.lat,lon=e.lon??e.center?.lon,kind=e.tags?.amenity
    if(lat===undefined||lon===undefined||!Number.isFinite(lat)||!Number.isFinite(lon)||!kind||!['hospital','police','fire_station'].includes(kind))return []
    return [{id:e.type+':'+e.id,name:e.tags?.name??'Unnamed '+kind.replace('_',' '),kind,lat,lon}]
   })
   setFacilities(rows);setFacilityStatus('Loaded '+rows.length+' OSM features at '+new Date().toISOString())
  }catch{setFacilityStatus('Facility source unavailable. Retry later; previously loaded records, if any, are retained.')}
 }
 const [incidents,setIncidents]=useState<Incident[]>([])
 const [kind,setKind]=useState('Medical')
 const [severity,setSeverity]=useState('High')
 const [point,setPoint]=useState<[number,number]>([21.1458,79.0882])
 const [next,setNext]=useState(1)
 return <section id="emergency" className="panel">
 <div className="panel-heading"><div><h2>Emergency intelligence</h2><p>Simulated incident management · Research prototype only</p></div></div>
 <p>No live dispatch, emergency monitoring or verified response times. For real emergencies in India call 112.</p>
 <div className="metrics"><article><p>Scenario incidents</p><h2>{incidents.length}</h2></article><article><p>Open</p><h2>{incidents.filter(i=>i.status==='Open').length}</h2></article><article><p>Resolved</p><h2>{incidents.filter(i=>i.status==='Resolved').length}</h2></article></div>
 <form onSubmit={e=>{e.preventDefault();setIncidents(old=>[...old,{id:next,kind,severity,lat:point[0],lon:point[1],status:'Open'}]);setNext(n=>n+1)}} style={{display:'flex',gap:12,flexWrap:'wrap',alignItems:'center',margin:'16px 0'}}>
 <label>Incident <select value={kind} onChange={e=>setKind(e.target.value)}>{['Medical','Fire','Flood','Road accident'].map(k=><option key={k}>{k}</option>)}</select></label>
 <label>Scenario severity <select value={severity} onChange={e=>setSeverity(e.target.value)}>{['Low','Moderate','High','Critical'].map(k=><option key={k}>{k}</option>)}</select></label>
 <span>Selected: {point[0].toFixed(5)}, {point[1].toFixed(5)}</span><button type="submit">Add simulated incident</button></form>
 <p>Click the map to choose an incident location. Records are temporary and reset on refresh.</p>
 <div style={{display:'flex',gap:12,flexWrap:'wrap',alignItems:'center',margin:'12px 0'}}><button type="button" disabled={facilityStatus.startsWith('Loading')} onClick={loadFacilities}>Load OSM emergency facilities</button><label>Facility type <select value={filter} onChange={e=>setFilter(e.target.value)}>{['All','hospital','police','fire_station'].map(k=><option key={k} value={k}>{k.replace('_',' ')}</option>)}</select></label><span role="status">{facilityStatus}</span></div>
 <p>OSM mapped locations in the provisional Nagpur study rectangle. Completeness, duplicates, access, operating hours and response capacity are not verified. Loading contacts the public Overpass service.</p>
 <MapContainer center={[21.1458,79.0882]} zoom={12} style={{height:420,width:'100%'}}><TileLayer attribution="&copy; OpenStreetMap contributors" url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"/><Pick onPick={(lat,lon)=>setPoint([lat,lon])}/><CircleMarker center={point} radius={7} pathOptions={{color:'#2563eb'}}/>{incidents.map(i=><CircleMarker key={i.id} center={[i.lat,i.lon]} radius={9} pathOptions={{color:i.status==='Resolved'?'#64748b':i.severity==='Critical'?'#b91c1c':'#ea580c',fillOpacity:.8}}><Popup>Scenario {i.id}: {i.kind} · {i.severity} · {i.status}</Popup></CircleMarker>)}{facilities.filter(f=>filter==='All'||f.kind===filter).map(f=><CircleMarker key={f.id} center={[f.lat,f.lon]} radius={6} pathOptions={{color:f.kind==='hospital'?'#15803d':f.kind==='police'?'#4338ca':'#dc2626',fillOpacity:.8}}><Popup>{f.name} · {f.kind.replace('_',' ')} · OSM location, unverified availability</Popup></CircleMarker>)}</MapContainer><p>Facilities: green hospitals · indigo police · red fire stations. OSM contributors, ODbL.</p>
 <div style={{overflowX:'auto'}}><table><thead><tr><th>ID</th><th>Incident</th><th>Severity</th><th>Status</th><th>Action</th></tr></thead><tbody>{incidents.map(i=><tr key={i.id}><td>{i.id}</td><td>{i.kind}</td><td>{i.severity}</td><td>{i.status}</td><td><button type="button" disabled={i.status==='Resolved'} onClick={()=>setIncidents(old=>old.map(x=>x.id===i.id?{...x,status:'Resolved'}:x))}>Resolve scenario</button></td></tr>)}</tbody></table></div>
 </section>
}
