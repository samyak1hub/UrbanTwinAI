import BuildingSearch from './BuildingSearch'
import type { SearchBuilding } from './BuildingSearch'
import { useEffect, useRef, useState } from 'react'
import * as maplibregl from 'maplibre-gl'
import 'maplibre-gl/dist/maplibre-gl.css'

maplibregl.setWorkerUrl('/workers/maplibre-gl-worker.mjs')

type Building = {
  name: string
  building: string
  height: number
  height_source: string
  osm_id: number
}

export default function CityMap3D() {
  const container = useRef<HTMLDivElement>(null)
  const mapRef = useRef<maplibregl.Map | null>(null)
  const [ready, setReady] = useState(false)
  const [showBuildings, setShowBuildings] = useState(true)
  const [minHeight, setMinHeight] = useState(0)
  const [selected, setSelected] = useState<Building | null>(null)
  const [status, setStatus] = useState('Loading 3D map...')

  useEffect(() => {
    if (!container.current) return

    const map = new maplibregl.Map({
      container: container.current,
      style: {
        version: 8,
        sources: {
          osm: {
            type: 'raster',
            tiles: [
              'https://tile.openstreetmap.org/{z}/{x}/{y}.png'
            ],
            tileSize: 256,
            attribution: '© OpenStreetMap contributors',
            maxzoom: 19
          }
        },
        layers: [
          {
            id: 'osm-base',
            type: 'raster',
            source: 'osm'
          }
        ]
      },
      center: [79.0882, 21.1458],
      zoom: 15.5,
      pitch: 50,
      bearing: -25,
      maxPitch: 70,
    })

    mapRef.current = map

    map.addControl(
      new maplibregl.NavigationControl({
        visualizePitch: true
      }),
      'top-right'
    )

    map.addControl(
      new maplibregl.FullscreenControl(),
      'top-right'
    )

    map.addControl(
      new maplibregl.ScaleControl(),
      'bottom-left'
    )

    map.on('load', () => {
      map.addSource('buildings', {
        type: 'geojson',
        data: '/data/nagpur_buildings.geojson'
      })

      map.addLayer({
        id: '3d-buildings',
        type: 'fill-extrusion',
        source: 'buildings',
        minzoom: 13,
        paint: {
          'fill-extrusion-color': [
            'interpolate',
            ['linear'],
            ['get', 'height'],
            0, '#b5b9a8',
            10, '#8daa91',
            25, '#587568',
            60, '#25483e'
          ],
          'fill-extrusion-height': ['get', 'height'],
          'fill-extrusion-base': 0,
          'fill-extrusion-opacity': 0.85
        }
      })

      map.addSource('study-area', {
        type: 'geojson',
        data: {
          type: 'Feature',
          properties: {},
          geometry: {
            type: 'Polygon',
            coordinates: [[
              [79.075, 21.135],
              [79.100, 21.135],
              [79.100, 21.155],
              [79.075, 21.155],
              [79.075, 21.135]
            ]]
          }
        }
      })

      map.addLayer({
        id: 'study-area-boundary',
        type: 'line',
        source: 'study-area',
        paint: {
          'line-color': '#b17b45',
          'line-width': 3,
          'line-dasharray': [3, 2]
        }
      })

      setStatus('3D map initialized')
      setReady(true)

      map.on('click', '3d-buildings', (event: maplibregl.MapLayerMouseEvent) => {
        const feature = event.features?.[0]

        if (feature?.properties) {
          setSelected(feature.properties as Building)
        }
      })

      map.on('mouseenter', '3d-buildings', () => {
        map.getCanvas().style.cursor = 'pointer'
      })

      map.on('mouseleave', '3d-buildings', () => {
        map.getCanvas().style.cursor = ''
      })
    })

    map.on('error', () => {
      setStatus('A map resource failed to load')
    })

    return () => {
      mapRef.current = null
      map.remove()
    }
  }, [])

  useEffect(() => {
    const map = mapRef.current

    if (!ready || !map?.getLayer('3d-buildings')) return

    map.setPaintProperty(
      '3d-buildings',
      'fill-extrusion-color',
      [
        'case',
        ['==', ['get', 'osm_id'], selected?.osm_id ?? -1],
        '#c58d59',
        [
          'interpolate',
          ['linear'],
          ['get', 'height'],
          0, '#b5b9a8',
          10, '#8daa91',
          25, '#587568',
          60, '#25483e'
        ]
      ]
    )
  }, [selected, ready])

  function locateBuilding(building: SearchBuilding) {
    const map = mapRef.current
    if (!map?.getLayer('3d-buildings')) return

    map.setLayoutProperty(
      '3d-buildings', 'visibility', 'visible'
    )
    map.setFilter('3d-buildings', null)

    setShowBuildings(true)
    setMinHeight(0)
    setSelected(building)

    map.flyTo({
      center: [building.longitude, building.latitude],
      zoom: 17.5,
      pitch: 50,
      bearing: -25,
      duration: 1600
    })
  }

  function changeCamera(pitch: number, zoom: number) {
    mapRef.current?.easeTo({
      pitch,
      zoom,
      bearing: pitch === 0 ? 0 : -25,
      duration: 1200
    })
  }

  function toggleBuildings() {
    const map = mapRef.current
    if (!map?.getLayer('3d-buildings')) return

    const next = !showBuildings
    map.setLayoutProperty(
      '3d-buildings',
      'visibility',
      next ? 'visible' : 'none'
    )
    setShowBuildings(next)
  }

  function filterHeight(value: number) {
    const map = mapRef.current
    if (!map?.getLayer('3d-buildings')) return

    map.setFilter('3d-buildings', [
      '>=', ['get', 'height'], value
    ])
    setMinHeight(value)
  }

  return (
    <div>
      <BuildingSearch
        onSelect={locateBuilding}
        disabled={!ready}
      />

      <div className="advanced-controls">
        <h3>3D Visualization Controls</h3>

        <div className="map-controls">
          <button
            disabled={!ready}
            onClick={() => {
              mapRef.current?.fitBounds(
                [[79.075, 21.135], [79.100, 21.155]],
                {
                  padding: 40,
                  pitch: 0,
                  bearing: 0,
                  duration: 1200
                }
              )
            }}
          >
            Study Area
          </button>

          <button disabled={!ready}
            onClick={() => changeCamera(0, 14.5)}>
            Top-down
          </button>

          <button disabled={!ready}
            onClick={() => changeCamera(50, 16)}>
            Aerial View
          </button>

          <button disabled={!ready}
            onClick={() => changeCamera(65, 17.5)}>
            Low-angle View
          </button>

          <button disabled={!ready}
            onClick={toggleBuildings}>
            {showBuildings ? 'Hide Buildings' : 'Show Buildings'}
          </button>
        </div>

        <label>
          Minimum building height: {minHeight} m
          <input
            type="range"
            min="0"
            max="50"
            step="1"
            disabled={!ready}
            value={minHeight}
            onChange={e => filterHeight(Number(e.target.value))}
          />
        </label>
      </div>
      <p>{status}</p>

      <div
        ref={container}
        style={{
          width: '100%',
          height: '550px',
          borderRadius: '12px',
          overflow: 'hidden'
        }}
      />

      <div className="height-legend">
        <strong>Building height</strong>
        <span><i style={{background: '#b5b9a8'}}/> 0 m</span>
        <span><i style={{background: '#8daa91'}}/> 10 m</span>
        <span><i style={{background: '#587568'}}/> 25 m</span>
        <span><i style={{background: '#25483e'}}/> 60+ m</span>
      </div>
      <p>
        OpenStreetMap building footprints.
        Heights may be estimated. Colours interpolate between legend values.
      </p>

      {selected && (
        <article className="building-inspector">
          <div className="inspector-heading">
            <small>BUILDING INSPECTOR</small>
            <button
              aria-label="Close building inspector"
              onClick={() => setSelected(null)}
            >
              ×
            </button>
          </div>

          <h3>{selected.name}</h3>

          <dl>
            <dt>Building type</dt>
            <dd>{selected.building === 'yes'
              ? 'Unspecified'
              : selected.building}</dd>

            <dt>Modelled height</dt>
            <dd>{selected.height} m</dd>

            <dt>Height source</dt>
            <dd>{selected.height_source}</dd>

            <dt>OSM ID</dt>
            <dd>{selected.osm_id}</dd>
          </dl>

          <p className="inspector-note">
            Building heights may be estimated.
          </p>

          <div className="inspector-actions">
            <a
              href={`https://www.openstreetmap.org/way/${selected.osm_id}`}
              target="_blank"
              rel="noopener noreferrer"
            >
              View on OpenStreetMap
            </a>

            <button onClick={() => {
              const blob = new Blob(
                [JSON.stringify(selected, null, 2)],
                { type: 'application/json' }
              )
              const url = URL.createObjectURL(blob)
              const link = document.createElement('a')
              link.href = url
              link.download = `building-${selected.osm_id}.json`
              link.click()
              setTimeout(() => URL.revokeObjectURL(url), 1000)
            }}>
              Export building data
            </button>
          </div>
        </article>
      )}
    </div>
  )
}
