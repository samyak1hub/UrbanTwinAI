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
      <div className="advanced-controls">
        <h3>3D Visualization Controls</h3>

        <div className="map-controls">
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
        <article>
          <h3>Selected Building</h3>
          <p>Name: {selected.name}</p>
          <p>Type: {selected.building}</p>
          <p>Height: {selected.height} metres</p>
          <p>Height source: {selected.height_source}</p>
          <p>OSM ID: {selected.osm_id}</p>
          <button onClick={() => setSelected(null)}>
            Close details
          </button>
        </article>
      )}
    </div>
  )
}
