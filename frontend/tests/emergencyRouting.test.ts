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
