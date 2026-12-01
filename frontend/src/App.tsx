import { lazy, Suspense } from 'react'
import { useEffect, useState } from 'react'
import { MapContainer, TileLayer, CircleMarker, Popup } from 'react-leaflet'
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

const CityMap3D = lazy(() => import('./components/CityMap3D'))

function App() {
  const [mapMode, setMapMode] = useState<'2D' | '3D'>('2D')
  const [city, setCity] = useState<City | null>(null)
  const [modules, setModules] = useState<Module[]>([])
  const [health, setHealth] = useState('Connecting')
  const [error, setError] = useState('')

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

  return (
    <div className="dashboard">
      <aside className="sidebar">
        <h2>UrbanTwin<span> AI</span></h2>
        <p>Intelligent City Platform</p>
        <hr />
        <small>COMMAND CENTER</small>
        <a href="#overview">City Overview</a>
        <a href="#city-map">City Map</a>
        <a href="#modules">AI Modules</a>
        <hr />
        <small>Development Prototype</small>
      </aside>

      <main>
        <header>
          <div>
            <small>SMART CITY COMMAND CENTER</small>
            <h1>Urban Intelligence Dashboard</h1>
            <p>Nagpur, Maharashtra, India</p>
          </div>
          <div className="status">
            Backend: {health}
          </div>
        </header>

        {error && <p role="alert">{error}</p>}

        <section id="overview" className="metrics">
          <article>
            <p>Target City</p>
            <h2>{city?.name ?? 'Loading'}</h2>
          </article>
          <article>
            <p>Backend Status</p>
            <h2>{health}</h2>
          </article>
          <article>
            <p>Registered Modules</p>
            <h2>{modules.length}</h2>
          </article>
          <article>
            <p>Platform Version</p>
            <h2>0.1.0</h2>
          </article>
        </section>

        <section id="city-map" className="panel">
          <h2>Geospatial City Overview</h2>
          <p>Interactive geographical map</p>
          <div className="map-controls">
            <button onClick={() => setMapMode('2D')}>
              2D Map
            </button>
            <button onClick={() => setMapMode('3D')}>
              3D Digital Twin
            </button>
          </div>
          {mapMode === '3D' && (
      <Suspense fallback={<p>Loading 3D engine...</p>}>
        <CityMap3D />
      </Suspense>
    )}

          {city && mapMode === '2D' && (
            <MapContainer
              center={[city.latitude, city.longitude]}
              zoom={12}
              scrollWheelZoom={true}
              style={{ height: '480px', width: '100%' }}
            >
              <TileLayer
                attribution="&copy; OpenStreetMap contributors"
                url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"
              />
              <CircleMarker
                center={[city.latitude, city.longitude]}
                radius={9}
                pathOptions={{ color: '#0284c7' }}
              >
                <Popup>{city.name}, {city.state}</Popup>
              </CircleMarker>
            </MapContainer>
          )}
        </section>

        <section id="modules" className="panel">
          <h2>Intelligence Modules</h2>
          <div className="modules">
            {modules.map(module => (
              <article key={module.name}>
                <h3>{module.name}</h3>
                <p>Status: {module.status}</p>
              </article>
            ))}
          </div>
        </section>

        <footer>
          UrbanTwin AI — Research and Development Platform
        </footer>
      </main>
    </div>
  )
}

export default App
