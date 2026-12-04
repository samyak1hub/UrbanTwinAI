import {useState} from 'react'
import {MapContainer,TileLayer,CircleMarker,Popup,useMapEvents} from 'react-leaflet'
type Incident={id:number;kind:string;severity:string;lat:number;lon:number;status:'Open'|'Resolved'}
function Pick({onPick}:{onPick:(lat:number,lon:number)=>void}){
 useMapEvents({click:e=>onPick(e.latlng.lat,e.latlng.lng)})
 return null
}
export default function EmergencyIntelligence(){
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
 <MapContainer center={[21.1458,79.0882]} zoom={12} style={{height:420,width:'100%'}}><TileLayer attribution="&copy; OpenStreetMap contributors" url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"/><Pick onPick={(lat,lon)=>setPoint([lat,lon])}/><CircleMarker center={point} radius={7} pathOptions={{color:'#2563eb'}}/>{incidents.map(i=><CircleMarker key={i.id} center={[i.lat,i.lon]} radius={9} pathOptions={{color:i.status==='Resolved'?'#64748b':i.severity==='Critical'?'#b91c1c':'#ea580c',fillOpacity:.8}}><Popup>Scenario {i.id}: {i.kind} · {i.severity} · {i.status}</Popup></CircleMarker>)}</MapContainer>
 <div style={{overflowX:'auto'}}><table><thead><tr><th>ID</th><th>Incident</th><th>Severity</th><th>Status</th><th>Action</th></tr></thead><tbody>{incidents.map(i=><tr key={i.id}><td>{i.id}</td><td>{i.kind}</td><td>{i.severity}</td><td>{i.status}</td><td><button type="button" disabled={i.status==='Resolved'} onClick={()=>setIncidents(old=>old.map(x=>x.id===i.id?{...x,status:'Resolved'}:x))}>Resolve scenario</button></td></tr>)}</tbody></table></div>
 </section>
}
