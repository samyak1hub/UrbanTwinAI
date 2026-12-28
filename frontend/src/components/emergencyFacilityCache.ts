export type Facility = {
  id: string
  name: string
  kind: string
  lat: number
  lon: number
}

type BoundsCheck = (lat: number, lon: number) => boolean

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value)
}

function isValidTimestamp(value: unknown): value is string {
  if (typeof value !== 'string') return false
  const time = Date.parse(value)
  return Number.isFinite(time) && new Date(time).toISOString() === value
}

export function isFacility(value: unknown, inside: BoundsCheck): value is Facility {
  if (!isRecord(value)) return false
  const { id, name, kind, lat, lon } = value
  return typeof id === 'string' && typeof name === 'string' &&
    typeof kind === 'string' && ['hospital', 'police', 'fire_station'].includes(kind) &&
    typeof lat === 'number' && Number.isFinite(lat) &&
    typeof lon === 'number' && Number.isFinite(lon) && inside(lat, lon)
}

export function parseFacilityCache(value: unknown, inside: BoundsCheck) {
  const empty = { rows: [] as Facility[], at: '' }
  if (!isRecord(value) || !Array.isArray(value.rows) || !isValidTimestamp(value.at)) {
    return empty
  }
  const rows = value.rows.filter((row): row is Facility => isFacility(row, inside))
  return rows.length ? { rows, at: value.at } : empty
}
