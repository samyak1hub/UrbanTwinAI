export type Edge={id:string;from:string;to:string;km:number;speedKmh:number}
export function shortestPath(edges:Edge[],start:string,end:string,mode:'distance'|'time'='time'){
 const graph=new Map<string,Edge[]>()
 for(const e of edges){
  if(!Number.isFinite(e.km)||e.km<=0||!Number.isFinite(e.speedKmh)||e.speedKmh<=0)continue
  const list=graph.get(e.from)??[];list.push(e);graph.set(e.from,list)
 }
 const costs=new Map<string,number>([[start,0]])
 const prev=new Map<string,Edge>()
 const queue=new Set<string>([start])
 while(queue.size){
  let node:string|undefined
  for(const n of queue)if(node===undefined||costs.get(n)!<costs.get(node)!)node=n
  if(node===undefined)break
  queue.delete(node)
  if(node===end){
   const route:Edge[]=[];let cursor=end
   while(cursor!==start){const e=prev.get(cursor);if(!e)return null;route.unshift(e);cursor=e.from}
   return {edges:route,distanceKm:route.reduce((s,e)=>s+e.km,0),minutes:route.reduce((s,e)=>s+60*e.km/e.speedKmh,0)}
  }
  for(const e of graph.get(node)??[]){
   const cost=costs.get(node)!+(mode==='distance'?e.km:60*e.km/e.speedKmh)
   if(cost<(costs.get(e.to)??Infinity)){costs.set(e.to,cost);prev.set(e.to,e);queue.add(e.to)}
  }
 }
 return null
}
