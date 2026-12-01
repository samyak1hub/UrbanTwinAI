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
      pitch: 60,
      bearing: -25,
      maxPitch: 85,
    })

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
            0, '#64748b',
            10, '#38bdf8',
            25, '#2563eb',
            60, '#7c3aed'
          ],
          'fill-extrusion-height': ['get', 'height'],
          'fill-extrusion-base': 0,
          'fill-extrusion-opacity': 0.85
        }
      })

      setStatus('3D map initialized')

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

    return () => map.remove()
  }, [])

  return (
    <div>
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

      <p>
        Source: OpenStreetMap.
        Building heights may be estimated.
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
