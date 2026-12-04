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
 const key=(p:number[])=>[p[1],p[0]].map(v=>v.toFixed(6)).join(',')
 const edges=network.features.filter((f:any)=>f.properties.passenger_access&&f.geometry.coordinates.length>=2).map((f:any)=>{
 const p=f.properties,c=f.geometry.coordinates
 const speed=metrics[p.edge_id]?.speed_kmh
 return {id:p.edge_id,from:key(c[0]),to:key(c[c.length-1]),km:p.length_m/1000,speedKmh:typeof speed==='number'&&speed>=0?Math.max(1,speed):p.speed_limit_kmh}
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
