import { Radar } from 'lucide-react'
import { TrafficCone } from 'lucide-react'
import DeferredSection from './components/DeferredSection'
import { lazy, Suspense, useEffect, useState } from 'react'
import { MapContainer, TileLayer, CircleMarker, Popup, useMap } from 'react-leaflet'
import {
  LayoutDashboard, Map, Layers, PanelLeftClose,
  PanelLeftOpen, MapPin, Activity, Building2,
  Database, Globe2, ChevronRight, CarFront,
  Leaf, Droplets, Zap, Satellite, Shield,
  Brain, Box
} from 'lucide-react'
import 'leaflet/dist/leaflet.css'
import './App.css'

type City = {
  name: string
  state: string
  country: string
  latitude: number
  longitude: number
  timezone: string
}

type Module = {
  name: string
  status: string
}

const UrbanAnalytics = lazy(
  () => import('./components/UrbanAnalytics')
)

const TrafficIntelligence = lazy(
  () => import('./components/TrafficIntelligence')
)

const CityMap3D = lazy(() => import('./components/CityMap3D'))

const TrafficCommandCentre = lazy(
  () => import('./components/TrafficCommandCentre')
)

const UrbanScenario = lazy(() => import('./components/UrbanScenario'))

const ElevationMap = lazy(() => import('./components/ElevationMap'))

const FloodMap = lazy(() => import('./components/FloodMap'))

const EnvironmentalIntelligence = lazy(() => import('./components/EnvironmentalIntelligence'))

const EnergyIntelligence = lazy(() => import('./components/EnergyIntelligence'))

const SatelliteIntelligence = lazy(() => import('./components/SatelliteIntelligence'))

const EmergencyIntelligence = lazy(() => import('./components/EmergencyIntelligence'))

const AgenticIntelligence = lazy(() => import('./components/AgenticIntelligence'))

const TrafficExplainability = lazy(() => import('./components/TrafficExplainability'))

const navigation = [
  { id: 'explainability', label: 'Model explainability', icon: Brain },
  { id: 'agentic', label: 'Agentic intelligence', icon: Brain },
  { id: 'emergency', label: 'Emergency intelligence', icon: Shield },
  { id: 'satellite', label: 'Satellite intelligence', icon: Satellite },
  { id: 'energy', label: 'Energy intelligence', icon: Zap },
  { id: 'environment', label: 'Environmental intelligence', icon: Leaf },
  { id: 'flood', label: 'Flood intelligence', icon: Droplets },
  { id: 'elevation', label: 'Elevation intelligence', icon: Satellite },
  { id: 'scenario', label: 'Urban scenario lab', icon: Droplets },
  { id: 'mobility', label: 'Mobility command centre', icon: Radar },
  { id: 'traffic', label: 'Traffic intelligence', icon: TrafficCone },
  { id: 'analytics', label: 'Urban analytics', icon: Database },
  { id: 'overview', label: 'City overview', icon: LayoutDashboard },
  { id: 'city-map', label: 'Spatial explorer', icon: Map },
  { id: 'modules', label: 'Intelligence modules', icon: Layers }
]

const moduleIcons = [
  Box, CarFront, Leaf, Droplets,
  Zap, Satellite, Shield, Brain
]

function MapResize() {
  const map = useMap()

  useEffect(() => {
    const observer = new ResizeObserver(() => {
      map.invalidateSize({ pan: false })
    })

    observer.observe(map.getContainer())

    const timer = setTimeout(() => {
      map.invalidateSize()
    }, 300)

    return () => {
      observer.disconnect()
      clearTimeout(timer)
    }
  }, [map])

  return null
}

function App() {
  const [collapsed, setCollapsed] = useState(false)
  const [active, setActive] = useState('overview')
  const [mapMode, setMapMode] = useState<'2D' | '3D'>('2D')
  const [city, setCity] = useState<City | null>(null)
  const [modules, setModules] = useState<Module[]>([])
  const [health, setHealth] = useState('Connecting')
  const [error, setError] = useState('')
  const [buildingCount, setBuildingCount] = useState<number | null>(null)

  useEffect(() => {
    async function loadData() {
      try {
        const responses = await Promise.all([
          fetch('/api/v1/health'),
          fetch('/api/v1/city'),
          fetch('/api/v1/modules')
        ])

        if (responses.some(r => !r.ok)) {
          throw new Error('API request failed')
        }

        const [h, c, m] = await Promise.all(
          responses.map(r => r.json())
        )

        setHealth(h.status)
        setCity(c)
        setModules(m.modules)
        setError('')
      } catch {
        setHealth('Unavailable')
        setError('Unable to connect to the backend.')
      }
    }

    loadData()
    const timer = setInterval(loadData, 30000)
    return () => clearInterval(timer)
  }, [])

  useEffect(() => {
    fetch('/data/nagpur_buildings.geojson')
      .then(r => {
        if (!r.ok) throw new Error('Dataset unavailable')
        return r.json()
      })
      .then(data => setBuildingCount(data.features.length))
      .catch(() => setBuildingCount(null))
  }, [])

  const operational = health.toLowerCase() === 'healthy'

  return (
    <div className={`dashboard ${collapsed ? 'collapsed' : ''}`}>

      <aside className="sidebar">
        <div className="brand">
          <img src="/urbantwin.svg" alt="" />
          {!collapsed && (
            <div>
              <h2>urbantwin<span>.</span></h2>
              <p>Urban intelligence</p>
            </div>
          )}
        </div>

        <button
          className="collapse-button"
          aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          onClick={() => setCollapsed(!collapsed)}
        >
          {collapsed ? <PanelLeftOpen size={18}/> : <PanelLeftClose size={18}/>}
        </button>

        <nav>
          {!collapsed && <small>WORKSPACE</small>}

          {navigation.map(item => (
            <a
              key={item.id}
              href={`#${item.id}`}
              title={item.label}
              aria-current={active === item.id ? 'location' : undefined}
              className={active === item.id ? 'active' : ''}
              onClick={() => setActive(item.id)}
            >
              <item.icon size={19}/>
              {!collapsed && <span>{item.label}</span>}
            </a>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <Globe2 size={20}/>
          {!collapsed && (
            <div>
              <strong>Research workspace</strong>
              <p>Nagpur pilot study · Phase 7</p>
            </div>
          )}
        </div>
      </aside>

      <main>
        <div className="topbar">
          <div className="breadcrumb">
            Workspace <ChevronRight size={14}/> 
            {navigation.find(n => n.id === active)?.label}
          </div>

          <div className="location">
            <MapPin size={15}/>
            {city?.name ?? 'Nagpur'}, India
          </div>
        </div>

        <header id="overview">
          <div>
            <div className="eyebrow">URBAN RESEARCH PLATFORM</div>
            <h1>City overview</h1>
            <p>Spatial intelligence and infrastructure planning.</p>
          </div>

          <div className={`status ${operational ? 'online' : 'offline'}`}>
            <span className="status-dot"/>
            {operational ? 'System operational' : health}
          </div>
        </header>

        {error && <div className="error-message" role="alert">{error}</div>}

        <section className="metrics">
          <article>
            <div className="metric-label">
              Mapped buildings <Building2 size={19}/>
            </div>
            <h2>{buildingCount?.toLocaleString('en-IN') ?? '—'}</h2>
            <p>Downloaded OSM footprints</p>
          </article>

          <article>
            <div className="metric-label">
              Study area <MapPin size={19}/>
            </div>
            <h2>Central Nagpur</h2>
            <p>Limited pilot coverage</p>
          </article>

          <article>
            <div className="metric-label">
              System health <Activity size={19}/>
            </div>
            <h2>{operational ? 'Operational' : health}</h2>
            <p>Checked every 30 seconds</p>
          </article>

          <article>
            <div className="metric-label">
              Registered modules <Database size={19}/>
            </div>
            <h2>{modules.length}</h2>
            <p>Research and development</p>
          </article>
        </section>

        <section id="city-map" className="panel map-panel">
          <div className="panel-heading">
            <div>
              <h2>Spatial explorer</h2>
              <p>Explore Nagpur's urban environment.</p>
            </div>

            <div className="segmented">
              <button
                className={mapMode === '2D' ? 'selected' : ''}
                aria-pressed={mapMode === '2D'}
                onClick={() => setMapMode('2D')}
              >
                <Map size={16}/> 2D Map
              </button>
              <button
                className={mapMode === '3D' ? 'selected' : ''}
                aria-pressed={mapMode === '3D'}
                onClick={() => setMapMode('3D')}
              >
                <Box size={16}/> 3D Twin
              </button>
            </div>
          </div>

          {mapMode === '3D' && (
            <Suspense fallback={<div className="loading">Loading spatial engine...</div>}>
              <CityMap3D/>
            </Suspense>
          )}

          {city && mapMode === '2D' && (
            <MapContainer
              center={[city.latitude, city.longitude]}
              zoom={13}
              scrollWheelZoom={true}
              style={{height: '520px', width: '100%'}}
            >
              <MapResize />
              <TileLayer
                attribution="&copy; OpenStreetMap contributors"
                url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"
              />
              <CircleMarker
                center={[city.latitude, city.longitude]}
                radius={8}
                pathOptions={{
                  color: '#25483e',
                  fillColor: '#8daa91',
                  fillOpacity: 0.8
                }}
              >
                <Popup>{city.name}, {city.state}</Popup>
              </CircleMarker>
            </MapContainer>
          )}

          {!city && mapMode === '2D' && (
            <div className="loading">Waiting for city data...</div>
          )}

          <div className="map-caption">
            <span><Database size={13}/> OpenStreetMap</span>
            <span>Research visualization · Not a survey-grade model</span>
          </div>
        </section>

        <DeferredSection
          sectionId="analytics"
          label="Urban Analytics"
          active={active === 'analytics'}
          minHeight={420}
        >
          <Suspense fallback={
            <section id="analytics" className="panel"
              style={{ minHeight: 420 }}>
              Loading Urban Analytics...
            </section>
          }>
            <UrbanAnalytics />
          </Suspense>
        </DeferredSection>

        <DeferredSection
          sectionId="traffic"
          label="Traffic Intelligence"
          active={active === 'traffic'}
          minHeight={420}
        >
          <Suspense fallback={
            <section id="traffic" className="panel"
              style={{ minHeight: 420 }}>
              Loading Traffic Intelligence...
            </section>
          }>
            <TrafficIntelligence />
          </Suspense>
        </DeferredSection>

        <DeferredSection
          sectionId="mobility"
          label="Mobility Command Centre"
          active={active === 'mobility'}
          minHeight={620}
        >
          <Suspense fallback={
            <section id="mobility" className="panel"
              style={{ minHeight: 620 }}>
              Loading Mobility Command Centre...
            </section>
          }>
            <TrafficCommandCentre />
          </Suspense>
        </DeferredSection>

        <DeferredSection sectionId="scenario" label="Urban scenario laboratory" active={active === 'scenario'} minHeight={360}>
          <Suspense fallback={<section id="scenario" className="panel">Loading scenario laboratory...</section>}>
            <UrbanScenario />
          </Suspense>
        </DeferredSection>

        <DeferredSection sectionId="elevation" label="Elevation intelligence" active={active === 'elevation'} minHeight={620}>
          <Suspense fallback={<section id="elevation" className="panel">Loading elevation intelligence...</section>}><ElevationMap /></Suspense>
        </DeferredSection>

        <DeferredSection sectionId="flood" label="Flood intelligence" active={active === 'flood'} minHeight={620}>
          <Suspense fallback={<section id="flood" className="panel">Loading flood intelligence...</section>}><FloodMap /></Suspense>
        </DeferredSection>

        <DeferredSection sectionId="environment" label="Environmental intelligence" active={active === 'environment'} minHeight={420}>
          <Suspense fallback={<section id="environment" className="panel">Loading environmental intelligence...</section>}><EnvironmentalIntelligence /></Suspense>
        </DeferredSection>

        <DeferredSection sectionId="energy" label="Energy intelligence" active={active === 'energy'} minHeight={420}>
          <Suspense fallback={<section id="energy" className="panel">Loading energy intelligence...</section>}><EnergyIntelligence /></Suspense>
        </DeferredSection>

        <DeferredSection sectionId="satellite" label="Satellite intelligence" active={active === 'satellite'} minHeight={620}>
          <Suspense fallback={<section id="satellite" className="panel">Loading satellite intelligence...</section>}><SatelliteIntelligence /></Suspense>
        </DeferredSection>

        <DeferredSection sectionId="emergency" label="Emergency intelligence" active={active === 'emergency'} minHeight={620}>
          <Suspense fallback={<section id="emergency" className="panel">Loading emergency intelligence...</section>}><EmergencyIntelligence /></Suspense>
        </DeferredSection>

        <DeferredSection sectionId="agentic" label="Agentic intelligence" active={active === 'agentic'} minHeight={420}>
          <Suspense fallback={<section id="agentic" className="panel">Loading agentic intelligence...</section>}><AgenticIntelligence /></Suspense>
        </DeferredSection>

        <DeferredSection sectionId="explainability" label="Model explainability" active={active === 'explainability'} minHeight={420}>
          <Suspense fallback={<section id="explainability" className="panel">Loading explanations...</section>}><TrafficExplainability /></Suspense>
        </DeferredSection>

        <section id="modules" className="panel">
          <div className="panel-heading">
            <div>
              <h2>Planning & intelligence</h2>
              <p>Urban research and analytical capabilities.</p>
            </div>
          </div>

          <div className="modules">
            {modules.map((module, index) => {
              const Icon = moduleIcons[index % moduleIcons.length]
              return (
                <article key={module.name}>
                  <div className="module-icon"><Icon size={22}/></div>
                  <h3>{module.name}</h3>
                  <span className="module-status">{module.status}</span>
                </article>
              )
            })}
          </div>
        </section>

        <footer>
          <strong>UrbanTwin AI</strong>
          <span>Urban research and planning platform</span>
          <span>Research edition · Phase 7</span>
        </footer>
      </main>
    </div>
  )
}

export default App
