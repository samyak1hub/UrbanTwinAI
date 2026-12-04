export type EmergencyFacility = {id:string;name:string;kind:string;lat:number;lon:number}
export function distanceKm(a:[number,number],b:[number,number]){
 const rad=Math.PI/180
 const dLat=(b[0]-a[0])*rad,dLon=(b[1]-a[1])*rad
 const h=Math.sin(dLat/2)**2+Math.cos(a[0]*rad)*Math.cos(b[0]*rad)*Math.sin(dLon/2)**2
 return 6371*2*Math.asin(Math.sqrt(Math.min(1,Math.max(0,h))))
}
export function facilityCandidates(point:[number,number],kind:string,facilities:EmergencyFacility[]){
 const types:Record<string,string[]>={Medical:['hospital'],Fire:['fire_station'],Flood:['fire_station','police'],'Road accident':['hospital','police']}
 return facilities.filter(f=>(types[kind]??[]).includes(f.kind))
  .map(f=>({...f,distanceKm:distanceKm(point,[f.lat,f.lon])}))
  .sort((a,b)=>a.distanceKm-b.distanceKm||a.id.localeCompare(b.id)).slice(0,5)
}
