import assert from 'node:assert/strict'
import {test} from 'node:test'
import {shortestPath} from '../src/components/emergencyRouting.ts'

const edges=[
 {id:'direct',from:'A',to:'B',km:1,speedKmh:5},
 {id:'first',from:'A',to:'C',km:1,speedKmh:60},
 {id:'second',from:'C',to:'B',km:1,speedKmh:60}
]
test('distance and time optimization select different paths',()=>{
 assert.deepEqual(shortestPath(edges,'A','B','distance')?.edges.map(e=>e.id),['direct'])
 assert.deepEqual(shortestPath(edges,'A','B','time')?.edges.map(e=>e.id),['first','second'])
 assert.equal(shortestPath(edges,'A','B','time')?.minutes,2)
})
test('directed roads and disconnected destinations',()=>{
 assert.equal(shortestPath(edges,'B','A'),null)
 assert.equal(shortestPath(edges,'A','D'),null)
})
test('invalid edge costs are ignored',()=>{
 assert.equal(shortestPath([{id:'bad',from:'A',to:'B',km:1,speedKmh:0}],'A','B'),null)
})
test('same origin and destination',()=>{
 assert.equal(shortestPath(edges,'A','A')?.distanceKm,0)
})

import {applyFloodStress} from '../src/components/emergencyFlood.ts'
test('flood stress changes optimal route without mutating baseline',()=>{
 const roads=[{id:'direct',from:'A',to:'B',km:1,speedKmh:60},{id:'first',from:'A',to:'C',km:0.75,speedKmh:60},{id:'second',from:'C',to:'B',km:0.75,speedKmh:60}]
 const stressed=applyFloodStress(roads,{direct:100,first:0,second:0})
 assert.equal(roads[0].speedKmh,60)
 assert.equal(stressed[0].speedKmh,30)
 assert.deepEqual(shortestPath(stressed,'A','B','time')?.edges.map(e=>e.id),['first','second'])
})
test('missing and invalid flood scores retain baseline speed and unknown status',()=>{
 const result=applyFloodStress(edges,{direct:null,first:101,second:NaN})
 assert.deepEqual(result.map(e=>e.speedKmh),edges.map(e=>e.speedKmh))
 assert.ok(result.every(e=>!e.floodKnown))
 assert.throws(()=>applyFloodStress(edges,{},1))
})
test('zero flood score retains speed and counts as known',()=>{
 const result=applyFloodStress(edges,{direct:0})
 assert.equal(result[0].speedKmh,edges[0].speedKmh)
 assert.equal(result[0].floodKnown,true)
 assert.equal(result[1].floodKnown,false)
})
