import { Shape, Path, ExtrudeGeometry, Vector2 } from 'three'
import { MercatorCoordinate } from 'maplibre-gl'

/** Local metre coordinates, east and north, relative to a geographic origin. */
export function createArchitecturalGeometry(
  polygon: GeoJSON.Position[][],
  origin: MercatorCoordinate,
  height: number,
): ExtrudeGeometry | null {
  if (!Number.isFinite(height) || height <= 0 || !polygon.length) return null
  const scale = origin.meterInMercatorCoordinateUnits()
  const convert = (ring: GeoJSON.Position[]) => {
    if (ring.length < 4 || ring.some(p => !Number.isFinite(p[0]) || !Number.isFinite(p[1]) || Math.abs(p[1]) >= 85)) return []
    const points: Vector2[] = []
    for (const p of ring) {
      const m = MercatorCoordinate.fromLngLat([p[0], p[1]])
      const point = new Vector2((m.x - origin.x) / scale, (origin.y - m.y) / scale)
      if (!points.length || !point.equals(points[points.length - 1])) points.push(point)
    }
    if (points.length > 1 && points[0].equals(points[points.length - 1])) points.pop()
    // Reject collapsed rings without simplifying valid footprint corners.
    if (points.length < 3) return []
    const first = points[0]
    let area = 0
    for (let i = 1; i + 1 < points.length; i++) {
      const a = points[i], b = points[i + 1]
      area += (a.x - first.x) * (b.y - first.y) - (a.y - first.y) * (b.x - first.x)
    }
    return Math.abs(area) > 1e-8 ? points : []
  }
  const outer = convert(polygon[0])
  if (outer.length < 3) return null
  const shape = new Shape(outer)
  for (const ring of polygon.slice(1)) {
    const points = convert(ring)
    if (points.length >= 3) shape.holes.push(new Path(points))
  }
  // Three.js assigns material index 0 to caps and 1 to side walls.
  const geometry = new ExtrudeGeometry(shape, { depth: height, bevelEnabled: false, steps: 1 })
  geometry.computeBoundingBox()
  return geometry
}
