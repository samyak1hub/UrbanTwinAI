import { useEffect, useState } from 'react'
import './UrbanScenario.css'

type Result = {
  environment: { rainfall_excess_mm_h: number }
  flood: { illustrative_drainage_stress: number }
  mobility: { illustrative_disruption_index: number }
  response: { recommendation: string }
  limitations: string[]
}

export default function UrbanScenario() {
  const [rain, setRain] = useState(45)
  const [drain, setDrain] = useState(30)
  const [exposure, setExposure] = useState(40)
  const [result, setResult] = useState<Result | null>(null)
  const [error, setError] = useState('')
  useEffect(() => {
    const controller = new AbortController()
    const timer = window.setTimeout(async () => {
      setResult(null)
      setError('')
      try {
        const query = new URLSearchParams({ rainfall_mm_h: String(rain), drainage_capacity_mm_h: String(drain), exposed_road_fraction: String(exposure / 100) })
        const response = await fetch('/api/v1/intelligence/scenario?' + query, { signal: controller.signal })
        if (!response.ok) throw new Error('Scenario unavailable')
        const data = await response.json()
        if (!controller.signal.aborted) setResult(data)
      } catch {
        if (!controller.signal.aborted) setError('Scenario service unavailable. Change an input to retry.')
      }
    }, 250)
    return () => { window.clearTimeout(timer); controller.abort() }
  }, [rain, drain, exposure])
  return <section id="scenario" className="panel urban-scenario">
    <div className="panel-heading"><div><h2>Urban scenario laboratory</h2><p>Explore hypothetical rainfall and mobility interactions.</p></div></div>
    <p className="scenario-notice">Research simulation only. Not live weather, a flood forecast, or emergency guidance.</p>
    <div className="scenario-controls">
      <label>Rainfall: {rain} mm/h<input type="range" min="0" max="300" value={rain} onChange={e => { setResult(null); setRain(Number(e.target.value)) }}/></label>
      <label>Drainage capacity: {drain} mm/h<input type="range" min="1" max="300" value={drain} onChange={e => { setResult(null); setDrain(Number(e.target.value)) }}/></label>
      <label>Assumed road exposure: {exposure}%<input type="range" min="0" max="100" value={exposure} onChange={e => { setResult(null); setExposure(Number(e.target.value)) }}/></label>
    </div>
    <div aria-live="polite">
      {error ? <p role="alert">{error}</p> : !result ? <p>Calculating scenario…</p> : <>
        <div className="scenario-results">
          <article><h3>Environment</h3><strong>{result.environment.rainfall_excess_mm_h} mm/h</strong><p>Rainfall exceeding assumed drainage</p></article>
          <article><h3>Drainage stress</h3><strong>{result.flood.illustrative_drainage_stress.toFixed(2)}</strong><meter min={0} max={1} value={result.flood.illustrative_drainage_stress}/><p>Illustrative index (0–1)</p></article>
          <article><h3>Mobility disruption</h3><strong>{result.mobility.illustrative_disruption_index.toFixed(2)}</strong><meter min={0} max={1} value={result.mobility.illustrative_disruption_index}/><p>Illustrative index (0–1)</p></article>
        </div>
        <h3>Research recommendation</h3><p>{result.response.recommendation}. No routing has been executed.</p>
        <details><summary>Model assumptions and limitations</summary><ul>{result.limitations.map(item => <li key={item}>{item}</li>)}</ul></details>
      </>}
    </div>
  </section>
}
