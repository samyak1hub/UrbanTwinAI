import assert from 'node:assert/strict'
import {test} from 'node:test'
import {readFileSync} from 'node:fs'
import {shortestPath} from '../src/components/emergencyRouting.ts'
import type {Edge} from '../src/components/emergencyRouting.ts'
type Feature={properties:{passenger_access:boolean;edge_id:string;length_m:number;speed_limit_kmh:number};geometry:{coordinates:number[][]}}
type Facility={kind:string;lat:number;lon:number}
const read=(name:string)=>JSON.parse(readFileSync(new URL('../public/data/'+name,import.meta.url),'utf8'))
test('Nagpur directed road geometry and replay data support connected routes',()=>{
 const network=read('traffic_roads.geojson') as {features:Feature[]}
 const timeline=read('traffic_timeline.json')
 assert.ok(network.features.length>0)
 assert.ok(timeline.frames.length>0)
 const metrics=timeline.frames[0].roads as Record<string,{speed_kmh:number}>
 const topology=read('emergency/topology.json') as Record<string,{from:string;to:string}>
 const edges=network.features.filter((f:Feature)=>f.properties.passenger_access&&f.geometry.coordinates.length>=2).map((f:Feature)=>{
 const p=f.properties
 const speed=metrics[p.edge_id]?.speed_kmh
 return {id:p.edge_id,from:topology[p.edge_id].from,to:topology[p.edge_id].to,km:p.length_m/1000,speedKmh:typeof speed==='number'&&speed>=0?Math.max(1,speed):p.speed_limit_kmh}
 }).filter((e:Edge)=>e.from!==e.to&&e.km>0&&e.speedKmh>0&&Number.isFinite(e.km)&&Number.isFinite(e.speedKmh))
 assert.ok(edges.length>0)
 assert.ok(edges.some((e:Edge)=>typeof metrics[e.id]?.speed_kmh==='number'))
 const outgoing=new Map<string,Edge[]>()
 for(const e of edges){const list=outgoing.get(e.from)??[];list.push(e);outgoing.set(e.from,list)}
 const pair=edges.find((e:Edge)=>(outgoing.get(e.to)??[]).some(n=>n.to!==e.from))
 assert.ok(pair,'Expected connected directed edges')
 const next=outgoing.get(pair.to)!.find(n=>n.to!==pair.from)
 const route=shortestPath(edges,pair.from,next!.to)
 assert.ok(route&&route.distanceKm>0&&route.minutes>0)
})

test('mapped facilities have reachable nearby road endpoints',()=>{
 const network=read('traffic_roads.geojson') as {features:Feature[]}
 const facilities=read('emergency/facilities.json').rows as Facility[]
 const topology=read('emergency/topology.json') as Record<string,{from:string;to:string}>
 const edges=network.features.filter((f:Feature)=>f.properties.passenger_access&&f.geometry.coordinates.length>=2).map((f:Feature)=>{
 const p=f.properties
 return {id:p.edge_id,from:topology[p.edge_id].from,to:topology[p.edge_id].to,km:p.length_m/1000,speedKmh:p.speed_limit_kmh}
 }).filter((e:Edge)=>e.from!==e.to&&e.km>0&&e.speedKmh>0&&Number.isFinite(e.km)&&Number.isFinite(e.speedKmh))
 const nodes=new Map<string,number[]>()
 for(const f of network.features){const t=topology[f.properties.edge_id],c=f.geometry.coordinates;if(t&&c.length>=2){nodes.set(t.from,c[0]);nodes.set(t.to,c[c.length-1])}}
 function nearest(lat:number,lon:number){
 const nearby:{node:string;distance:number}[]=[]
 for(const [node,coords] of nodes){const [b,a]=coords;const d=111.2*Math.hypot(a-lat,(b-lon)*Math.cos(lat*Math.PI/180));if(d<=0.5)nearby.push({node,distance:d})}
 return nearby.sort((a,b)=>a.distance-b.distance).slice(0,12).map(n=>n.node)
 }
 const start=nearest(21.1458,79.0882)
 assert.ok(start.length,'City centre must snap to road network')
 const hospitals=facilities.filter((f:Facility)=>f.kind==='hospital').sort((a:Facility,b:Facility)=>Math.hypot(a.lat-21.1458,a.lon-79.0882)-Math.hypot(b.lat-21.1458,b.lon-79.0882)).slice(0,5)
 assert.ok(hospitals.some((f:Facility)=>{const end=nearest(f.lat,f.lon);return start.some(a=>end.some(b=>a!==b&&shortestPath(edges,a,b,'time')!==null))}),'Expected at least one reachable shortlisted hospital')
})
