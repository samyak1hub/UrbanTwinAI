import { useEffect, useState } from 'react'
import { Search, MapPin, X } from 'lucide-react'

export type SearchBuilding = {
  name: string
  building: string
  height: number
  height_source: string
  osm_id: number
  osm_type?: string
  building_id?: string
  longitude: number
  latitude: number
}

type Feature = {
  properties: Omit<SearchBuilding, 'longitude' | 'latitude'>
  geometry: {
    type: string
    coordinates: number[][][]
  }
}

type Props = {
  onSelect: (building: SearchBuilding) => void
  disabled?: boolean
}

export default function BuildingSearch({
  onSelect,
  disabled
}: Props) {
  const [query, setQuery] = useState('')
  const [buildings, setBuildings] = useState<SearchBuilding[]>([])
  const [status, setStatus] = useState('Loading search index...')
  const [open, setOpen] = useState(false)

  useEffect(() => {
    const controller = new AbortController()

    fetch('/data/city-buildings/search-index.json', {signal: controller.signal})
      .then(async response => {
        if (!response.ok) throw new Error('City index unavailable')
        const records = await response.json() as SearchBuilding[]
        if (!Array.isArray(records) || !records.length) throw new Error('Invalid city index')
        if (!controller.signal.aborted) { setBuildings(records); setStatus('') }
      })
      .catch(() => {
        if (controller.signal.aborted) return
        return fetch('/data/nagpur_buildings.geojson', {
      signal: controller.signal
    })
      .then(response => {
        if (!response.ok) throw new Error('Dataset unavailable')
        return response.json()
      })
      .then(data => {
        const records = data.features
          .filter((feature: Feature) =>
            feature.geometry.type === 'Polygon' &&
            feature.geometry.coordinates[0]?.length > 1
          )
          .map((feature: Feature) => {
            const ring = feature.geometry.coordinates[0].slice(0, -1)

            const longitude = ring.reduce(
              (sum, point) => sum + point[0], 0
            ) / ring.length

            const latitude = ring.reduce(
              (sum, point) => sum + point[1], 0
            ) / ring.length

            return {
              ...feature.properties,
              longitude,
              latitude
            }
          })

        setBuildings(records)
        setStatus('')
      })
      .catch(() => {
        if (!controller.signal.aborted) {
          setStatus('Building search unavailable')
        }
      })

      })
    return () => controller.abort()
  }, [])

  const term = query.trim().toLowerCase()

  const results = term
    ? buildings.filter(building =>
        (
          !building.name.startsWith('Unnamed building') &&
          building.name.toLowerCase().includes(term)
        ) ||
        String(building.osm_id).includes(term) || building.building_id?.includes(term)
      ).slice(0, 8)
    : []

  return (
    <div className="building-search">
      <div className="search-field">
        <Search size={18}/>

        <input
          value={query}
          disabled={disabled || Boolean(status)}
          aria-label="Search buildings"
          placeholder="Search building name or OSM ID"
          onFocus={() => setOpen(true)}
          onChange={event => {
            setQuery(event.target.value)
            setOpen(true)
          }}
          onKeyDown={event => {
            if (event.key === 'Escape') setOpen(false)
          }}
        />

        {query && (
          <button
            aria-label="Clear search"
            onClick={() => {
              setQuery('')
              setOpen(false)
            }}
          >
            <X size={16}/>
          </button>
        )}
      </div>

      {status && <p>{status}</p>}
      {!status && <p>{buildings.length.toLocaleString()} searchable building records</p>}

      {open && term && (
        <div className="search-results">
          {results.length === 0 && (
            <p>No matching buildings found.</p>
          )}

          {results.map(building => (
            <button
              key={building.building_id ?? building.osm_id}
              onClick={() => {
                onSelect(building)
                setQuery(
                  building.name === 'Unnamed building'
                    ? String(building.osm_id)
                    : building.name
                )
                setOpen(false)
              }}
            >
              <MapPin size={18}/>
              <div>
                <strong>{building.name}</strong>
                <small>
                  OSM {building.osm_id} · {building.building}
                </small>
              </div>
            </button>
          ))}
        </div>
      )}
    </div>
  )
}
