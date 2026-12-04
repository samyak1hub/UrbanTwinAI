import assert from 'node:assert/strict'
import {test} from 'node:test'
import {readFileSync} from 'node:fs'
import {shortestPath} from '../src/components/emergencyRouting.ts'
const read=(name:string)=>JSON.parse(readFileSync(new URL('../public/data/'+name,import.meta.url),'utf8'))
test('Nagpur directed road geometry and replay data support connected routes',()=>{
 const network=read('traffic_roads.geojson')
 const timeline=read('traffic_timeline.json')
 assert.ok(network.features.length>0)
 assert.ok(timeline.frames.length>0)
 const metrics=timeline.frames[0].roads
 const topology=read('emergency/topology.json')
 const edges=network.features.filter((f:any)=>f.properties.passenger_access&&f.geometry.coordinates.length>=2).map((f:any)=>{
 const p=f.properties,c=f.geometry.coordinates
 const speed=metrics[p.edge_id]?.speed_kmh
 return {id:p.edge_id,from:topology[p.edge_id].from,to:topology[p.edge_id].to,km:p.length_m/1000,speedKmh:typeof speed==='number'&&speed>=0?Math.max(1,speed):p.speed_limit_kmh}
 }).filter((e:any)=>e.from!==e.to&&e.km>0&&e.speedKmh>0&&Number.isFinite(e.km)&&Number.isFinite(e.speedKmh))
 assert.ok(edges.length>0)
 assert.ok(edges.some((e:any)=>typeof metrics[e.id]?.speed_kmh==='number'))
 const outgoing=new Map<string,any[]>()
 for(const e of edges){const list=outgoing.get(e.from)??[];list.push(e);outgoing.set(e.from,list)}
 const pair=edges.find((e:any)=>(outgoing.get(e.to)??[]).some(n=>n.to!==e.from))
 assert.ok(pair,'Expected connected directed edges')
 const next=outgoing.get(pair.to)!.find(n=>n.to!==pair.from)
 const route=shortestPath(edges,pair.from,next.to)
 assert.ok(route&&route.distanceKm>0&&route.minutes>0)
})

test('mapped facilities have reachable nearby road endpoints',()=>{
 const network=read('traffic_roads.geojson')
 const facilities=read('emergency/facilities.json').rows
 const topology=read('emergency/topology.json')
 const edges=network.features.filter((f:any)=>f.properties.passenger_access&&f.geometry.coordinates.length>=2).map((f:any)=>{
 const p=f.properties,c=f.geometry.coordinates
 return {id:p.edge_id,from:topology[p.edge_id].from,to:topology[p.edge_id].to,km:p.length_m/1000,speedKmh:p.speed_limit_kmh}
 }).filter((e:any)=>e.from!==e.to&&e.km>0&&e.speedKmh>0&&Number.isFinite(e.km)&&Number.isFinite(e.speedKmh))
 const nodes=new Map<string,number[]>()
 for(const f of network.features){const t=topology[f.properties.edge_id],c=f.geometry.coordinates;if(t&&c.length>=2){nodes.set(t.from,c[0]);nodes.set(t.to,c[c.length-1])}}
 function nearest(lat:number,lon:number){
 const nearby:{node:string;distance:number}[]=[]
 for(const [node,coords] of nodes){const [b,a]=coords;const d=111.2*Math.hypot(a-lat,(b-lon)*Math.cos(lat*Math.PI/180));if(d<=0.5)nearby.push({node,distance:d})}
 return nearby.sort((a,b)=>a.distance-b.distance).slice(0,12).map(n=>n.node)
 }
 const start=nearest(21.1458,79.0882)
 assert.ok(start.length,'City centre must snap to road network')
 const hospitals=facilities.filter((f:any)=>f.kind==='hospital').sort((a:any,b:any)=>Math.hypot(a.lat-21.1458,a.lon-79.0882)-Math.hypot(b.lat-21.1458,b.lon-79.0882)).slice(0,5)
 assert.ok(hospitals.some((f:any)=>{const end=nearest(f.lat,f.lon);return start.some(a=>end.some(b=>a!==b&&shortestPath(edges,a,b,'time')!==null))}),'Expected at least one reachable shortlisted hospital')
})
