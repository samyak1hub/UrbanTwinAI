import './TrafficExplainability.css'
import { useState } from 'react'

type Global = { model: string; version: string; method: string; features: {feature: string; importance: number}[]; limitations: string[] }
type Local = { status: string; reason?: string; predicted_class?: string; model_probability?: number; base_value?: number; contributions?: {feature: string; contribution: number}[]; limitations?: string[]; road_id?: string; scenario?: string; forecast_minute?: number }

async function read<T>(path: string): Promise<T> {
  const response = await fetch('/api/v1/traffic/ai/explain/' + path, {signal: AbortSignal.timeout(30000)})
  if (!response.ok) throw new Error('Explanation unavailable (HTTP ' + response.status + ')')
  return response.json() as Promise<T>
}

export default function TrafficExplainability() {
  const [global, setGlobal] = useState<Global | null>(null)
  const [local, setLocal] = useState<Local | null>(null)
  const [scenario, setScenario] = useState('morning_rush')
  const [minute, setMinute] = useState(60)
  const [road, setRoad] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  async function load(kind: 'global' | 'road') {
    setBusy(true)
    setError('')
    if (kind === 'global') setGlobal(null)
    else setLocal(null)
    try {
      if (kind === 'global') setGlobal(await read<Global>('global'))
      else setLocal(await read<Local>('road?' + new URLSearchParams({scenario, minute: String(minute), road_id: road.trim()})))
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Explanation unavailable')
    } finally { setBusy(false) }
  }
  return <section id="explainability" className="panel explain-workspace">
    <div className="panel-heading"><div><h2>Traffic model explainability</h2><p>Understand simulation model predictions, not real-world causal effects.</p></div></div>
    <button disabled={busy} onClick={() => void load('global')}>Load global feature importance</button>
    {global && <div className="explain-result"><h3>{global.model} · {global.version}</h3><p>Method: {global.method}</p>
      {global.features.slice(0, 15).map(f => <div key={f.feature} className="explain-rank"><label>{f.feature} · {(f.importance * 100).toFixed(2)}%</label><progress aria-label={f.feature} value={f.importance} max={Math.max(...global.features.map(x=>x.importance),0.001)}/></div>)}
      {global.limitations.map(t => <p key={t}>{t}</p>)}
    </div>}
    <h3>Road-level attribution</h3>
    <form onSubmit={e => {e.preventDefault(); void load('road')}} style={{display:'flex',flexWrap:'wrap',gap:12,alignItems:'end'}}>
      <label>Scenario <select disabled={busy} value={scenario} onChange={e => setScenario(e.target.value)}>{['early_morning','morning_rush','afternoon','evening_rush','night','variable_demand'].map(s => <option key={s}>{s}</option>)}</select></label>
      <label>Replay minute <input disabled={busy} type="number" min={1} max={240} required value={minute} onChange={e => setMinute(Number(e.target.value))}/></label>
      <label>Road ID <input disabled={busy} required maxLength={128} value={road} onChange={e => setRoad(e.target.value)}/></label>
      <button disabled={busy || !road.trim()} type="submit">Explain prediction</button>
    </form>
    {busy && <p role="status">Loading explanation…</p>}
    {error && <p role="alert">{error}</p>}
    {local && (local.status !== 'ready' ? <p role="status">{local.reason ?? 'Attribution unavailable'}</p> : <div className="explain-result">
      <h4>{local.road_id} · {local.scenario} · forecast minute {local.forecast_minute}</h4>
      <div className="explain-kpis"><article>Predicted class: {local.predicted_class} · Model probability: {local.model_probability == null ? 'Unavailable' : (local.model_probability*100).toFixed(2)}%</article><article>Baseline probability: {local.base_value == null ? 'Unavailable' : (local.base_value*100).toFixed(2)}%</article></div>
      <p>Signed contributions in percentage points (top 15 by magnitude).</p>
      <div className="attribution-chart">{local.contributions?.slice(0,15).map(f => <div className="attribution-row" key={f.feature}><span>{f.feature}</span><div className="attribution-track"><i className={f.contribution >= 0 ? 'positive' : 'negative'} style={{width: (Math.abs(f.contribution)/Math.max(...(local.contributions ?? []).map(x=>Math.abs(x.contribution)),0.000001)*50)+'%'}}/></div><strong>{f.contribution >= 0 ? '+' : ''}{(f.contribution*100).toFixed(3)} pp</strong></div>)}</div>
      {local.limitations?.map(t => <p key={t}>{t}</p>)}
    </div>)}
  </section>
}
