import { useState } from 'react'
import type { RoadProperties, RoadNetwork } from './TrafficMap'

export function roadLabel(road?: RoadProperties) {
  if (!road) return 'Road segment'
  const name = road.name && road.name !== 'Unnamed road' ? road.name : road.osm_name_en || road.osm_official_name || road.osm_name_mr || road.osm_name_hi || road.osm_alt_name
  return name || [road.osm_highway?.replaceAll('_', ' ') || 'Unclassified', 'road', road.osm_ref || road.edge_id].join(' · ')
}

export function RoadSearch({ network, onSelect }: { network: RoadNetwork | null; onSelect: (id: string) => void }) {
  const [query, setQuery] = useState('')
  const term = query.trim().toLowerCase()
  const matches = term ? network?.features.filter(({properties: p}) => [roadLabel(p), p.edge_id, p.osm_highway, p.osm_ref, p.osm_name_en, p.osm_name_mr, p.osm_name_hi, p.osm_alt_name].some(value => value?.toLowerCase().includes(term))).slice(0, 8) ?? [] : []
  return <div style={{marginBottom: 14}}>
    <label>Search roads<input type="search" value={query} onChange={e => setQuery(e.target.value)} placeholder="Name, class or road ID" style={{display:'block',width:'100%',padding:8,marginTop:6}} /></label>
    {matches.map(({properties: p}) => <button key={p.edge_id} onClick={() => {onSelect(p.edge_id);setQuery('')}} style={{display:'block',width:'100%',textAlign:'left',marginTop:5,padding:8}}>{roadLabel(p)} · {p.edge_id}</button>)}
    {term && !matches.length && <p>No matching roads.</p>}
  </div>
}

export function RoadMetadata({ road }: { road: RoadProperties }) {
  const fields = [
    ['Recorded name', road.name === 'Unnamed road' ? 'Not recorded' : road.name],
    ['Classification', road.osm_highway], ['Route reference', road.osm_ref],
    ['English', road.osm_name_en], ['Marathi', road.osm_name_mr], ['Hindi', road.osm_name_hi],
    ['Surface', road.osm_surface], ['One-way tag (OSM direction)', road.osm_oneway],
    ['OSM lanes', road.osm_lanes], ['OSM speed limit tag', road.osm_maxspeed],
    ['Bridge', road.osm_bridge], ['Tunnel', road.osm_tunnel], ['Elevation tag', road.osm_ele],
    ['SUMO length', road.length_m + ' m'], ['SUMO reference speed', road.speed_limit_kmh + ' km/h'],
  ]
  return <details style={{margin:'12px 0',fontSize:12,overflowWrap:'anywhere'}}><summary>Road metadata & sources</summary>
    <dl>{fields.map(([key,value]) => <div key={key} style={{margin:'8px 0'}}><dt>{key}</dt><dd style={{margin:0}}>{value || 'Not recorded'}</dd></div>)}</dl>
    <p>OSM snapshot tags, not independently verified. SUMO values are simulation parameters.</p>
    {road.osm_way_id && <a style={{color:'inherit',textDecoration:'underline'}} href={'https://www.openstreetmap.org/way/'+road.osm_way_id} target="_blank" rel="noreferrer">Original OSM way</a>}
  </details>
}
