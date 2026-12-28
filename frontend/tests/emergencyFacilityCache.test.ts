import assert from 'node:assert/strict'
import test from 'node:test'
import { parseFacilityCache } from '../src/components/emergencyFacilityCache.ts'

const at = '2026-12-28T10:00:00.000Z'
const site = { id: '1', name: 'City Hospital', kind: 'hospital', lat: 21, lon: 79 }
const inside = (lat: number, lon: number) => lat === 21 && lon === 79
const empty = { rows: [], at: '' }
const valid = { rows: [site], at }

const cases = [
  ['valid cache', valid, valid],
  ['null', null, empty],
  ['array', [site], empty],
  ['string', 'hello', empty],
  ['missing rows', { at }, empty],
  ['invalid rows', { rows: 'oops', at }, empty],
  ['missing timestamp', { rows: [site] }, empty],
  ['numeric timestamp', { ...valid, at: 123 }, empty],
  ['invalid date', { ...valid, at: 'yesterday' }, empty],
  ['impossible date', { ...valid, at: '2026-02-30T00:00:00.000Z' }, empty],
  ['no usable rows', { rows: [null, 1, {}], at }, empty],
  ['mixed rows', { rows: [
    null, site, { ...site, kind: 'shop' }, { ...site, lat: 0 }, { ...site, id: 5 },
  ], at }, valid],
] as const

for (const [label, input, expected] of cases) {
  test(label, () => {
    assert.deepEqual(parseFacilityCache(input, inside), expected)
  })
}
