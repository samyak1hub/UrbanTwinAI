import { useEffect, useState } from 'react'
import './EnvironmentalIntelligence.css'

const fields = [['pm2_5','PM2.5'],['pm10','PM10'],['carbon_monoxide','CO'],['nitrogen_dioxide','NO₂'],['sulphur_dioxide','SO₂'],['ozone','O₃']]
type Payload = { status: string; retrieved_at: string; latitude: number; longitude: number; times: string[]; pollutants: Record<string, (number | null)[]>; unit: string }

export default function EnvironmentalIntelligence() {
  const [data,setData] = useState<Payload|null>(null)
  const [status,setStatus] = useState('Loading modeled concentrations…')
  const [field,setField] = useState('pm2_5')
  const [hour,setHour] = useState(0)
  const [refresh,setRefresh] = useState(0)
  useEffect(() => {
    const controller = new AbortController()
    setStatus('Loading modeled concentrations…')
    setData(null)
    fetch('/api/v1/environment/air-quality',{signal:controller.signal}).then(async r => {
      if (!r.ok) throw new Error('Unavailable')
      const p: Payload = await r.json()
      if (p.status !== 'available' || !p.times?.length) throw new Error('Unavailable')
      if (controller.signal.aborted) return
      const now = Date.now()
      const index = p.times.reduce((best,t,i) => Math.abs(Date.parse(t)-now)<Math.abs(Date.parse(p.times[best])-now)?i:best,0)
      setHour(index); setData(p); setStatus('Available')
    }).catch(() => { if (!controller.signal.aborted) setStatus('Environmental data unavailable. Try again later.') })
    return () => controller.abort()
  },[refresh])
  const values = data?.pollutants[field] ?? []
  const max = Math.max(1,...values.map(v=>v??0))
  const format = (t:string) => new Date(t).toLocaleString('en-IN',{timeZone:'Asia/Kolkata',dateStyle:'medium',timeStyle:'short'})
  return <section id="environment" className="panel environment-panel">
    <div className="panel-heading"><div><h2>Environmental intelligence</h2><p>Nagpur regional air quality · Modeled concentrations</p></div><button className="environment-refresh" onClick={()=>setRefresh(n=>n+1)}>Refresh data</button></div>
    <p className="environment-note">Open-Meteo / CAMS global · Approx. 45 km model resolution. Not ground-station observations, street-level estimates or Indian AQI.</p>
    <p role="status">{status}</p>
    {data && <><p>Retrieved: {format(data.retrieved_at)} IST · Model initialization time unavailable · Grid: {data.latitude.toFixed(2)}, {data.longitude.toFixed(2)}</p>
    <label>Valid time (IST) <select value={hour} onChange={e=>setHour(Number(e.target.value))}>{data.times.map((t,i)=><option key={t} value={i}>{format(t)}</option>)}</select></label>
    <div className="environment-metrics">{fields.map(([key,label])=><button key={key} aria-pressed={field===key} onClick={()=>setField(key)}><span>{label}</span><strong>{data.pollutants[key]?.[hour]?.toFixed(1)??'Unavailable'}</strong><small>{data.unit}</small></button>)}</div>
    <h3>{fields.find(f=>f[0]===field)?.[1]} hourly modeled concentrations</h3>
    <div className="environment-chart" aria-label="Hourly concentration timeline">{values.map((v,i)=><button key={i} title={`${format(data.times[i])}: ${v??'Unavailable'} ${data.unit}`} aria-label={`${format(data.times[i])}: ${v??'Unavailable'}`} aria-pressed={hour===i} onClick={()=>setHour(i)}><span style={{height:v===null?'0%':`${Math.max(2,v/max*100)}%`}}/>{v===null?'×':''}</button>)}</div><small>Hourly valid times in IST · Missing values marked × · Chart scale varies by pollutant</small></>}
    <p><a href="https://open-meteo.com/" target="_blank" rel="noreferrer">Open-Meteo</a> · <a href="https://atmosphere.copernicus.eu/" target="_blank" rel="noreferrer">Copernicus Atmosphere Monitoring Service</a></p>
  </section>
}
