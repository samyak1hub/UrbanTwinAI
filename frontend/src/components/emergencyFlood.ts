import type {Edge} from './emergencyRouting'
export function applyFloodStress<T extends Edge>(edges:T[],scores:Record<string,number|null>,maximumReduction=0.5){
 if(!Number.isFinite(maximumReduction)||maximumReduction<0||maximumReduction>0.9)throw Error('Invalid speed reduction')
 return edges.map(e=>{
  const score=scores[e.id]
  const known=typeof score==='number'&&Number.isFinite(score)&&score>=0&&score<=100
  return {...e,floodKnown:known,speedKmh:known?e.speedKmh*(1-maximumReduction*score/100):e.speedKmh}
 })
}
export async function fetchFloodScores(intensity:number,signal:AbortSignal){
 const response=await fetch('/api/v1/flood/scenario?'+new URLSearchParams({intensity_mm_h:String(intensity)}),{signal})
 if(!response.ok)throw Error('Flood scenario unavailable')
 const data=await response.json()
 if(!Array.isArray(data.roads))throw Error('Invalid flood scenario')
 return Object.fromEntries(data.roads.map((r:{road_id:string;score:number|null})=>[r.road_id,r.score])) as Record<string,number|null>
}
