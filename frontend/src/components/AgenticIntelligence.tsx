import { useState } from 'react'
import './AgenticIntelligence.css'

type Evidence = {module:string; metric:string; value:number|null; unit:string; source:string; source_kind:string; observed_at:string|null; spatial_scope:string; availability:string; limitations:string[]}
type Result = {coverage:{available:number;expected:number}; evidence:Evidence[]; experiments:{id:string;evidence:string[];proposal:string;limitation:string}[]; limitations:string[]; evaluated_at:string; scenario:{traffic:string;minute:number;rainfall_mm_h:number}}

export default function AgenticIntelligence() {
  const [scenario,setScenario] = useState('morning_rush')
  const [minute,setMinute] = useState(60)
  const [rainfall,setRainfall] = useState(50)
  const [result,setResult] = useState<Result|null>(null)
  const [busy,setBusy] = useState(false)
  const [error,setError] = useState('')
  async function run() {
    setBusy(true); setError(''); setResult(null)
    try {
      const params = new URLSearchParams({traffic_scenario:scenario,minute:String(minute),rainfall:String(rainfall)})
      const response = await fetch('/api/v1/agentic/scenario?'+params, {signal:AbortSignal.timeout(60000)})
      if (!response.ok) throw new Error('Scenario unavailable')
      setResult(await response.json() as Result)
    } catch { setError('Unable to evaluate scenario. Please retry.') }
    finally { setBusy(false) }
  }
  return <section id="agentic" className="panel">
    <div className="panel-heading"><div><h2>Agentic intelligence</h2><p>Cross-module research scenario coordinator</p></div></div>
    <p>Simulation and modeled evidence only. Human review required. No autonomous dispatch or infrastructure control.</p>
    <fieldset disabled={busy} style={{display:'flex',flexWrap:'wrap',gap:16,padding:16,border:'1px solid #527562'}}>
      <label>Traffic scenario <select value={scenario} onChange={e=>setScenario(e.target.value)}>{['early_morning','morning_rush','afternoon','evening_rush','night','variable_demand'].map(s=><option key={s} value={s}>{s.replaceAll('_',' ')}</option>)}</select></label>
      <label>Replay minute <input type="number" min={1} max={235} value={minute} onChange={e=>setMinute(e.target.valueAsNumber)}/></label>
      <label>Rainfall (mm/h) <input type="number" min={0} max={300} value={rainfall} onChange={e=>setRainfall(e.target.valueAsNumber)}/></label>
      <button disabled={!Number.isInteger(minute)||minute<1||minute>235||!Number.isFinite(rainfall)||rainfall<0||rainfall>300} onClick={run}>{busy?'Evaluating…':'Evaluate scenario'}</button>
    </fieldset>
    {error && <p role="alert">{error}</p>}
    {result && <div aria-live="polite">
      <h3>Evidence coverage: {result.coverage.available}/{result.coverage.expected}</h3>
      <p>{result.scenario.traffic} · minute {result.scenario.minute} · {result.scenario.rainfall_mm_h} mm/h</p>
      <p>Evaluated: {result.evaluated_at}</p>
      <div className="modules">{result.evidence.map(e=><article key={e.module} data-availability={e.availability}>
        <h3>{e.module}</h3><p>{e.metric.replaceAll('_',' ')}</p>
        <h2>{e.value===null?'Unavailable':e.value.toLocaleString()} {e.value!==null?e.unit:''}</h2>
        <p className="agent-status">{e.availability} · {e.source_kind}</p><p>{e.source}</p><p>{e.spatial_scope}</p>
        <p>{e.observed_at??'No timestamp'}</p>{e.limitations.map(l=><p key={l}>{l}</p>)}
      </article>)}</div>
      <h3>Suggested research experiments</h3>
      {!result.experiments.length && <p>No experiment triggered by available evidence.</p>}
      {result.experiments.map(e=><article key={e.id} className="agent-experiment"><h4>{e.proposal}</h4><p>Evidence: {e.evidence.join(', ')}</p><p>{e.limitation}</p></article>)}
      {result.limitations.map(l=><p key={l}>{l}</p>)}
    </div>}
  </section>
}
