import BuildingSearch from './BuildingSearch'
import type { SearchBuilding } from './BuildingSearch'
import { useEffect, useMemo, useRef, useState } from 'react'
import * as maplibregl from 'maplibre-gl'
import 'maplibre-gl/dist/maplibre-gl.css'

maplibregl.setWorkerUrl('/workers/maplibre-gl-worker.mjs')

type Landmark = { type: 'Feature'; geometry: { type: 'Point'; coordinates: [number, number] }; properties: { name: string; category: string; osm_id: number; osm_type?: 'node' | 'way' | 'relation' } }

type Building = {
  name: string
  building: string
  height: number
  height_source: string
  osm_id: number
  osm_type?: string
  building_id?: string
}

// Decorative pilot: block lettering built from geographic polygons, not building data.
function cityTitleGeometry(): GeoJSON.FeatureCollection<GeoJSON.Polygon> {
  const glyphs: Record<string, string[]> = {
    N: ['10001','11001','10101','10011','10001','10001','10001'],
    A: ['01110','10001','10001','11111','10001','10001','10001'],
    G: ['01111','10000','10000','10111','10001','10001','01111'],
    P: ['11110','10001','10001','11110','10000','10000','10000'],
    U: ['10001','10001','10001','10001','10001','10001','01110'],
    R: ['11110','10001','10001','11110','10100','10010','10001']
  }
  const features: GeoJSON.Feature<GeoJSON.Polygon>[] = []
  const word = 'NAGPUR'
  const cell = 14
  const point = (x: number, y: number): [number, number] => [
    79.0882 + x * cell / (111320 * Math.cos(21.1458 * Math.PI / 180)),
    21.1458 + y * cell / 111320
  ]
  for (let i = 0; i < word.length; i++) {
    glyphs[word[i]].forEach((row, r) => {
      for (let j = 0; j < row.length; j++) {
        if (row[j] !== '1') continue
        const x = i * 6 + j - 17.5
        const y = 3.5 - r
        features.push({type: 'Feature', properties: {decorative: true}, geometry: {
          type: 'Polygon', coordinates: [[point(x,y), point(x,y-1), point(x+1,y-1), point(x+1,y), point(x,y)]]
        }})
      }
    })
  }
  return {type: 'FeatureCollection', features}
}

export default function CityMap3D() {
  const container = useRef<HTMLDivElement>(null)
  const mapRef = useRef<maplibregl.Map | null>(null)
  const [landmarks, setLandmarks] = useState<Landmark[]>([])
  const [landmarkError, setLandmarkError] = useState('')
  const [showLandmarks, setShowLandmarks] = useState(true)
  const [category, setCategory] = useState('')
  const [search, setSearch] = useState('')
  const [activeLandmark, setActiveLandmark] = useState<Landmark | null>(null)
  const filtered = useMemo(() => landmarks.filter(l => (!category || l.properties.category === category) && `${l.properties.name} ${l.properties.osm_id}`.toLowerCase().includes(search.trim().toLowerCase())), [landmarks, category, search])
  const categories = useMemo(() => [...new Set(landmarks.map(l => l.properties.category))].sort(), [landmarks])
  useEffect(() => {
    const controller = new AbortController()
    fetch('/data/landmarks.geojson', {signal: controller.signal}).then(r => {
      if (!r.ok) throw new Error('Landmarks unavailable')
      return r.json()
    }).then(d => { if (!controller.signal.aborted) setLandmarks(d.features) })
      .catch(() => { if (!controller.signal.aborted) setLandmarkError('Landmark data unavailable') })
    return () => controller.abort()
  }, [])
  const [showCityTitle, setShowCityTitle] = useState(false)
  const [ready, setReady] = useState(false)
  const [tourStep, setTourStep] = useState(-1)
  const tourTimer = useRef<number | undefined>(undefined)
  const tourGeneration = useRef(0)
  const [tourLabel, setTourLabel] = useState('')
  const landmarkTourStops = useMemo(() => {
    const seen = new Set<string>()
    return filtered.filter(l => {
      const name = l.properties.name.trim().toLowerCase()
      if (!name || seen.has(name) || !l.geometry.coordinates.every(Number.isFinite)) return false
      seen.add(name)
      return true
    }).slice(0, 6).map(l => ({name: l.properties.name, center: l.geometry.coordinates, zoom: 17, pitch: 45, bearing: -25, landmark: l}))
  }, [filtered])
  const tourStops = [
    {name: 'City overview', center: [79.0882, 21.1458] as [number, number], zoom: 12, pitch: 0, bearing: 0},
    {name: 'Central Nagpur', center: [79.0882, 21.1458] as [number, number], zoom: 15.5, pitch: 45, bearing: -25},
    {name: 'Southern pilot area', center: [79.085, 21.138] as [number, number], zoom: 16.5, pitch: 60, bearing: 35},
    {name: 'Eastern pilot area', center: [79.096, 21.148] as [number, number], zoom: 16, pitch: 50, bearing: -45}
  ]
  const [material, setMaterial] = useState<'height' | 'stone' | 'clay'>('height')
  const [lighting, setLighting] = useState<'day' | 'warm' | 'soft'>('day')
  const [buildingOpacity, setBuildingOpacity] = useState(85)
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
    let tileRequest: AbortController | undefined
    let manifest: { zoom: number; tiles: string[]; building_count: number } | undefined
    let disposed = false
    const tileCache = new Map<string, GeoJSON.FeatureCollection>()
    const maxCachedTiles = 48
    const maxConcurrentTiles = 6
    let renderedTileKey: string | undefined
    const loadVisibleBuildings = async () => {
      tileRequest?.abort()
      const request = new AbortController()
      tileRequest = request
      try {
        if (!manifest) {
          const response = await fetch('/data/city-buildings/manifest.json', {signal: request.signal})
          if (!response.ok) throw new Error('Manifest unavailable')
          manifest = await response.json()
        }
        if (!manifest || disposed || request.signal.aborted) return
        const source = map.getSource('buildings') as maplibregl.GeoJSONSource
        if (!source) return
        const n = 2 ** manifest.zoom
        const x = (lon: number) => Math.floor((lon + 180) / 360 * n)
        const y = (lat: number) => Math.floor((1 - Math.asinh(Math.tan(lat * Math.PI / 180)) / Math.PI) / 2 * n)
        const bounds = map.getBounds()
        const zoom = map.getZoom()
        const padding = zoom >= 15 ? 1 : 0
        const tiles = zoom < 13 ? [] : manifest.tiles.filter(tile => {
          const [tx, ty] = tile.replace('.geojson', '').split('-').map(Number)
          return tx >= x(bounds.getWest()) - padding && tx <= x(bounds.getEast()) + padding && ty >= y(bounds.getNorth()) - padding && ty <= y(bounds.getSouth()) + padding
        })
        const tileKey = tiles.join('|')
        if (tileKey === renderedTileKey) {
          if (zoom < 13) setStatus('Zoom in to view 3D buildings')
          return
        }
        const collections: GeoJSON.FeatureCollection[] = []
        const loadTile = async (tile: string) => {
          const cached = tileCache.get(tile)
          if (cached) {
            tileCache.delete(tile)
            tileCache.set(tile, cached)
            return cached
          }
          const response = await fetch(`/data/city-buildings/${tile}`, {signal: request.signal})
          if (!response.ok) throw new Error('Building tile unavailable')
          const collection = await response.json() as GeoJSON.FeatureCollection
          if (!disposed && !request.signal.aborted) {
            tileCache.set(tile, collection)
            while (tileCache.size > maxCachedTiles) {
              const oldest = tileCache.keys().next().value
              if (oldest === undefined) break
              tileCache.delete(oldest)
            }
          }
          return collection
        }
        for (let offset = 0; offset < tiles.length; offset += maxConcurrentTiles) {
          if (disposed || request.signal.aborted) return
          collections.push(...await Promise.all(tiles.slice(offset, offset + maxConcurrentTiles).map(loadTile)))
        }
        if (disposed || request.signal.aborted) return
        const features = [...new Map(collections.flatMap(c => c.features).map(f => [f.properties?.building_id ?? `${f.properties?.osm_type ?? 'way'}/${f.properties?.osm_id ?? JSON.stringify(f.geometry)}`, f])).values()]
        source.setData({type: 'FeatureCollection', features})
        renderedTileKey = tileKey
        setStatus(map.getZoom() < 13 ? 'Zoom in to view 3D buildings' : `${features.length.toLocaleString()} buildings loaded · ${manifest.building_count.toLocaleString()} available`)
      } catch {
        if (!disposed && !request.signal.aborted) setStatus('Expanded building data unavailable; showing last loaded coverage')
      }
    }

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
          'fill-extrusion-height': ['interpolate', ['linear'], ['zoom'], 13, 0, 14.5, ['get', 'height']],
          'fill-extrusion-base': 0,
          'fill-extrusion-opacity': 0.85
        }
      })

      map.addSource('city-title-trial', {type: 'geojson', data: cityTitleGeometry()})
      map.addLayer({
        id: 'city-title-trial', type: 'fill-extrusion', source: 'city-title-trial',
        minzoom: 13, maxzoom: 17,
        layout: {visibility: 'none'},
        paint: {
          'fill-extrusion-color': '#c58d59',
          'fill-extrusion-base': 100,
          'fill-extrusion-height': 118,
          'fill-extrusion-opacity': 1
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

      map.addSource('landmarks', {type: 'geojson', data: {type: 'FeatureCollection', features: []}, cluster: true, clusterRadius: 45, clusterMaxZoom: 15})
      map.addLayer({id: 'landmark-clusters', type: 'circle', source: 'landmarks', filter: ['has', 'point_count'], paint: {'circle-radius': ['step', ['get', 'point_count'], 14, 30, 19, 100, 24], 'circle-color': '#365b48', 'circle-stroke-color': '#fff', 'circle-stroke-width': 2}})
      map.on('click', 'landmark-clusters', async e => {
        const feature = e.features?.[0]
        if (feature?.geometry.type !== 'Point') return
        try {
          const zoom = await (map.getSource('landmarks') as maplibregl.GeoJSONSource).getClusterExpansionZoom(Number(feature.properties.cluster_id))
          if (!disposed) map.easeTo({center: feature.geometry.coordinates as [number, number], zoom, duration: 900})
        } catch { /* Cluster may have changed during filtering. */ }
      })
      map.addLayer({id: 'landmark-points', type: 'circle', source: 'landmarks', filter: ['!', ['has', 'point_count']], paint: {'circle-radius': 6, 'circle-color': '#d59a40', 'circle-stroke-color': '#fff', 'circle-stroke-width': 1.5}})
      map.on('click', 'landmark-points', e => {
        const feature = e.features?.[0]
        if (feature?.geometry.type === 'Point') setActiveLandmark({type:'Feature', geometry: {type:'Point', coordinates: feature.geometry.coordinates as [number, number]}, properties: feature.properties as Landmark['properties']})
      })
      setStatus('3D map initialized')
      setReady(true)
      map.on('moveend', loadVisibleBuildings)
      void loadVisibleBuildings()

      map.on('click', '3d-buildings', (event: maplibregl.MapLayerMouseEvent) => {
        const feature = event.features?.[0]

        if (feature?.properties) {
          setActiveLandmark(null)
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
      disposed = true
      tourGeneration.current++
      window.clearTimeout(tourTimer.current)
      tileRequest?.abort()
      tileCache.clear()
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
        selected ? ['all', ['==', ['get', 'osm_id'], selected.osm_id], ['==', ['coalesce', ['get', 'osm_type'], 'way'], selected.osm_type ?? 'way']] : ['==', 1, 0],
        '#c58d59',
        material === 'stone' ? '#c5c0b2' : material === 'clay' ? '#b98b70' : [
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
  }, [selected, ready, material])

  useEffect(() => {
    const map = mapRef.current
    if (!ready || !map?.getLayer('3d-buildings')) return
    const presets = {
      day: {color: '#ffffff', intensity: 0.5, position: [1.5, 210, 35] as [number, number, number]},
      warm: {color: '#ffe0b5', intensity: 0.65, position: [1.5, 255, 65] as [number, number, number]},
      soft: {color: '#e5edff', intensity: 0.25, position: [1.5, 180, 20] as [number, number, number]}
    }
    map.setLight({anchor: 'map', ...presets[lighting]})
    map.setPaintProperty('3d-buildings', 'fill-extrusion-opacity', buildingOpacity / 100)
  }, [ready, lighting, buildingOpacity])

  useEffect(() => {
    const map = mapRef.current
    if (!ready || !map?.getLayer('landmark-points')) return
    const source = map.getSource('landmarks') as maplibregl.GeoJSONSource
    source.setData({type:'FeatureCollection', features: filtered})
    map.setLayoutProperty('landmark-points','visibility',showLandmarks ? 'visible' : 'none')
      map.setLayoutProperty('landmark-clusters','visibility',showLandmarks ? 'visible' : 'none')
  }, [ready, filtered, showLandmarks])

  useEffect(() => {
    const map = mapRef.current
    if (!ready || !map?.getLayer('city-title-trial')) return
    map.setLayoutProperty('city-title-trial', 'visibility', showCityTitle ? 'visible' : 'none')
  }, [ready, showCityTitle])

  function stopTour() {
    tourGeneration.current++
    window.clearTimeout(tourTimer.current)
    setTourStep(-1)
    setTourLabel('')
    mapRef.current?.stop()
  }

  function startTour(mode: 'city' | 'landmarks' = 'city') {
    const map = mapRef.current
    if (!map || !ready) return
    stopTour()
    const stops: (typeof tourStops[number] & {landmark?: Landmark})[] = mode === 'landmarks' ? landmarkTourStops : tourStops
    if (!stops.length) return
    if (mode === 'landmarks') { setShowLandmarks(true); setSelected(null) }
    const generation = tourGeneration.current
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    const advance = (index: number) => {
      if (generation !== tourGeneration.current || mapRef.current !== map) return
      if (index >= stops.length) { setTourStep(-1); setTourLabel('Tour complete'); return }
      setTourStep(index)
      const {center, zoom, pitch, bearing, landmark, name} = stops[index]
      setTourLabel(`${index + 1}/${stops.length} · ${name}`)
      if (landmark) setActiveLandmark(landmark)
      if (reduced) map.jumpTo({center, zoom, pitch, bearing})
      else map.flyTo({center, zoom, pitch, bearing, duration: 2400})
      tourTimer.current = window.setTimeout(() => advance(index + 1), reduced ? 3500 : 6000)
    }
    advance(0)
  }

  function locateBuilding(building: SearchBuilding) {
    stopTour()
    const map = mapRef.current
    if (!map?.getLayer('3d-buildings')) return

    map.setLayoutProperty(
      '3d-buildings', 'visibility', 'visible'
    )
    map.setFilter('3d-buildings', null)

    setShowBuildings(true)
    setMinHeight(0)
    setActiveLandmark(null)
    setSelected(building)

    map.flyTo({
      center: [building.longitude, building.latitude],
      zoom: 17.5,
      pitch: 50,
      bearing: -25,
      duration: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 1600
    })
  }

  function changeCamera(pitch: number, zoom: number) {
    stopTour()
    mapRef.current?.easeTo({
      pitch,
      zoom,
      bearing: pitch === 0 ? 0 : -25,
      duration: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 1200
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
    <div className="spatial-studio" onPointerDownCapture={e => { if (tourStep >= 0 && !(e.target as HTMLElement).closest('[data-tour-controls]')) stopTour() }} onKeyDownCapture={e => { if (tourStep >= 0 && e.key === 'Escape') stopTour() }} onWheelCapture={() => { if (tourStep >= 0) stopTour() }}>
      <aside className="spatial-tools" aria-label="Spatial exploration controls">
      <BuildingSearch
        onSelect={locateBuilding}
        disabled={!ready}
      />

      <div className="advanced-controls">
        <h3>Landmarks · {landmarks.length} OSM records</h3>
        {landmarkError && <p role="alert">{landmarkError}</p>}
        <label><input type="checkbox" checked={showLandmarks} onChange={e => { setShowLandmarks(e.target.checked); if (!e.target.checked) setActiveLandmark(null) }}/> Show landmarks</label>
        <label>Search landmarks<input value={search} onChange={e => { setSearch(e.target.value); setActiveLandmark(null) }} placeholder="Landmark name or OSM ID"/></label>
        <label>Category<select value={category} onChange={e => { setCategory(e.target.value); setActiveLandmark(null) }}><option value="">All categories</option>{categories.map(c => <option key={c}>{c}</option>)}</select></label>
        <p>{filtered.length} matching records</p>
        {(search || category) && <button onClick={() => {setSearch(''); setCategory(''); setActiveLandmark(null)}}>Clear filters</button>}
        {(search || category) && filtered.length === 0 && <p>No matching landmarks in the available OSM dataset.</p>}
        {(search || category) && <div>{filtered.slice(0,10).map(l => <button key={`${l.properties.osm_type ?? 'node'}/${l.properties.osm_id}`} disabled={!ready} onClick={() => {setShowLandmarks(true); setActiveLandmark(l); mapRef.current?.flyTo({center:l.geometry.coordinates,zoom:17,pitch:35,duration:1200})}}>{l.properties.name}</button>)}</div>}
        {activeLandmark && <article><strong>{activeLandmark.properties.name}</strong><p>{activeLandmark.properties.category} · {activeLandmark.geometry.coordinates.join(', ')}</p><a href={`https://www.openstreetmap.org/${activeLandmark.properties.osm_type ?? 'node'}/${activeLandmark.properties.osm_id}`} target="_blank" rel="noreferrer">View OSM record</a> <button onClick={() => setActiveLandmark(null)}>Close</button></article>}
        <p>© OpenStreetMap contributors · ODbL 1.0 · Locations not independently verified.</p>
      </div>
      <div className="advanced-controls">
        <h3>3D Visualization Controls</h3>
        <label>Building material<select value={material} onChange={e => setMaterial(e.target.value as typeof material)}><option value="height">Height analysis</option><option value="stone">Architectural stone</option><option value="clay">Clay model</option></select></label>
        <label>Lighting<select value={lighting} onChange={e => setLighting(e.target.value as typeof lighting)}><option value="day">Daylight</option><option value="warm">Warm directional light</option><option value="soft">Soft light</option></select></label>
        <label>Building opacity · {buildingOpacity}%<input type="range" min={25} max={100} step={5} value={buildingOpacity} onChange={e => setBuildingOpacity(Number(e.target.value))}/></label>
        <button onClick={() => {setMaterial('height'); setLighting('day'); setBuildingOpacity(85)}}>Reset appearance</button>
        <p>Illustrative materials and lighting; not surveyed facade colours or simulated cast shadows.</p>
        <div data-tour-controls>
          <h4>Cinematic city tour</h4>
          <button disabled={!ready || tourStep >= 0} onClick={() => startTour()}>Start city tour</button>
          <button disabled={!ready || tourStep >= 0 || !landmarkTourStops.length} onClick={() => startTour('landmarks')}>Tour matching landmarks ({landmarkTourStops.length})</button>
          <button disabled={tourStep < 0} onClick={stopTour}>Stop tour</button>
          <p role="status">{tourLabel || 'Explore four viewpoints or up to six matching OSM landmarks.'}</p>
        </div>
        <button disabled={!ready} aria-pressed={showCityTitle} onClick={() => {
          if (!showCityTitle) mapRef.current?.flyTo({center: [79.0882, 21.1458], zoom: 15.5, pitch: 45, bearing: 0})
          setShowCityTitle(!showCityTitle)
        }}>{showCityTitle ? 'Hide' : 'Show'} 3D NAGPUR title</button>
        {showCityTitle && <p>Decorative trial lettering · not a real structure · visible at zoom 13–17.</p>}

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
          <button disabled={!ready} onClick={() => mapRef.current?.flyTo({center:[79.0882,21.1458],zoom:11.5,pitch:0,bearing:0})}>City overview</button>
          <p>Expanded OSM building coverage loads as you navigate. The outlined area remains the original research pilot.</p>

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
      </aside>
      <div className="spatial-canvas">
      <p role="status">{status}</p>

      <div
        ref={container}
        style={{
          width: '100%',
          height: 'clamp(420px, 68vh, 850px)',
          borderRadius: '3px',
          overflow: 'hidden'
        }}
      />

      <div className="height-legend">
        {material === 'height' ? <><strong>Building height</strong>
        <span><i style={{background: '#b5b9a8'}}/> 0 m</span>
        <span><i style={{background: '#8daa91'}}/> 10 m</span>
        <span><i style={{background: '#587568'}}/> 25 m</span>
        <span><i style={{background: '#25483e'}}/> 60+ m</span></> : <><strong>Illustrative material</strong><span><i style={{background: material === 'stone' ? '#c5c0b2' : '#b98b70'}}/> {material === 'stone' ? 'Architectural stone' : 'Clay model'}</span></>}
        {selected && <span><i style={{background: '#c58d59'}}/> Selected building</span>}
      </div>
      <p>
        OpenStreetMap building footprints.
        Heights may be estimated. {material === 'height' ? 'Colours interpolate between legend values.' : 'Material colours are illustrative.'} Extrusion gradually reaches modelled height at zoom 14.5.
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

          <h3>{selected.name || `Unnamed building · OSM ${selected.osm_id}`}</h3>

          <dl>
            <dt>Building type</dt>
            <dd>{selected.building === 'yes'
              ? 'Unspecified'
              : selected.building}</dd>

            <dt>Modelled height</dt>
            <dd>{selected.height} m</dd>

            <dt>Height source</dt>
            <dd>{selected.height_source || 'Not recorded'}</dd>

            <dt>OSM feature type</dt>
            <dd>{selected.osm_type ?? 'way (default)'}</dd>

            <dt>OSM ID</dt>
            <dd>{selected.osm_id}</dd>
          </dl>

          <p className="inspector-note">
            Building heights may be estimated.
          </p>

          <div className="inspector-actions">
            <a
              href={`https://www.openstreetmap.org/${selected.osm_type === 'relation' ? 'relation' : 'way'}/${selected.osm_id}`}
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
    </div>
  )
}
