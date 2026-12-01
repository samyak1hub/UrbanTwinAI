import { useEffect, useState } from 'react'
import {
  BarChart, Bar, XAxis, YAxis,
  CartesianGrid, Tooltip, ResponsiveContainer
} from 'recharts'
import {
  Building2, MapPin, Ruler,
  Database, AlertTriangle, Download
} from 'lucide-react'
import {
  loadBuildingAnalytics,
  type BuildingAnalytics
} from '../services/buildingAnalytics'

export default function UrbanAnalytics() {
  const [data, setData] =
    useState<BuildingAnalytics | null>(null)

  const [error, setError] = useState('')

  useEffect(() => {
    let active = true

    loadBuildingAnalytics()
      .then(result => {
        if (active) setData(result)
      })
      .catch(() => {
        if (active) setError('Unable to load dataset')
      })

    return () => { active = false }
  }, [])

  if (error) return <p>{error}</p>
  if (!data) return <p>Analysing city dataset...</p>

  const metrics = [
    {
      label: 'Mapped buildings',
      value: data.total.toLocaleString(),
      icon: Building2
    },
    {
      label: 'Named buildings',
      value: data.named,
      icon: MapPin
    },
    {
      label: 'Average modelled height',
      value: data.averageHeight === null
        ? 'Unavailable'
        : `${data.averageHeight.toFixed(2)} m`,
      icon: Ruler
    },
    {
      label: 'OSM-tagged heights',
      value: data.taggedHeights,
      icon: Database
    }
  ]

  function exportCSV() {
    if (!data) return

    const escape = (value: unknown) => {
      let text = String(value ?? '')
      if (/^\s*[=+\-@]/.test(text)) {
        text = "'" + text
      }
      return '"' + text.replace(/"/g, '""') + '"'
    }

    const rows = [
      ['OSM ID', 'Name', 'Type', 'Height', 'Height Source'],
      ...data.buildings.map(b => [
        b.osm_id, b.name, b.building,
        b.height, b.height_source
      ])
    ]

    const csv = rows.map(
      row => row.map(escape).join(',')
    ).join('\n')

    const blob = new Blob([csv], {
      type: 'text/csv;charset=utf-8;'
    })

    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')

    link.href = url
    link.download = 'urbantwin-nagpur-buildings.csv'
    link.click()

    setTimeout(() => URL.revokeObjectURL(url), 1000)
  }

  return (
    <section id="analytics" className="panel urban-analytics">

      <div className="panel-heading">
        <div>
          <h2>Urban analytics</h2>
          <p>Building inventory and spatial data quality.</p>
        </div>

        <button
          className="analytics-export"
          onClick={exportCSV}
        >
          <Download size={16}/> Export CSV
        </button>
      </div>

      <div className="analytics-metrics">
        {metrics.map(metric => (
          <article key={metric.label}>
            <div className="metric-label">
              {metric.label}
              <metric.icon size={18}/>
            </div>
            <h2>{metric.value}</h2>
          </article>
        ))}
      </div>

      <div className="analytics-charts">

        <article>
          <h3>Building classification</h3>
          <p>Eight most common categories</p>

          <ResponsiveContainer width="100%" height={300}>
            <BarChart
              data={data.classification.slice(0, 8)}
              layout="vertical"
              margin={{left: 10, right: 20}}
            >
              <CartesianGrid
                strokeDasharray="3 3"
                stroke="#e1e6de"
                horizontal={false}
              />
              <XAxis type="number" allowDecimals={false}/>
              <YAxis
                type="category"
                dataKey="name"
                width={95}
                tick={{fontSize: 11}}
              />
              <Tooltip/>
              <Bar
                dataKey="count"
                name="Buildings"
                fill="#587568"
                radius={[0, 4, 4, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        </article>

        <article>
          <h3>Modelled height distribution</h3>
          <p>Building counts by height interval</p>

          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={data.distribution}>
              <CartesianGrid
                strokeDasharray="3 3"
                stroke="#e1e6de"
                vertical={false}
              />
              <XAxis
                dataKey="range"
                tick={{fontSize: 11}}
              />
              <YAxis allowDecimals={false}/>
              <Tooltip/>
              <Bar
                dataKey="count"
                name="Buildings"
                fill="#8daa91"
                radius={[4, 4, 0, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        </article>

      </div>

      <article className="data-quality">
        <h3>Dataset quality assessment</h3>

        <div className="quality-summary">
          <AlertTriangle size={22}/>
          <div>
            <strong>
              {data.estimatedPercentage.toFixed(2)}%
              {' '}default height estimates
            </strong>
            <p>
              Most building heights are estimated.
              They must not be treated as surveyed
              measurements.
            </p>
          </div>
        </div>

        {data.heightSources.map(source => (
          <div className="quality-row" key={source.name}>
            <div>
              <span>{source.name}</span>
              <strong>
                {source.count.toLocaleString()}
                {' '}({(source.count / data.total * 100).toFixed(2)}%)
              </strong>
            </div>

            <div className="quality-track">
              <div style={{
                width: `${source.count / data.total * 100}%`
              }}/>
            </div>
          </div>
        ))}

        <p>
          Source: OpenStreetMap · Central Nagpur pilot dataset
        </p>
      </article>

    </section>
  )
}
