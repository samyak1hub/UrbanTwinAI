import AgentNetwork, { type Graph, type Trace } from './AgentNetwork'
import ScenarioLab from './ScenarioLab'
import { useState } from 'react'
import { Brain, Activity, Droplets, Wind, Zap, Shield, ArrowRight, Database } from 'lucide-react'
import './AgenticIntelligence.css'

type Evidence = {module:string; metric:string; value:number|null; unit:string; source:string; source_kind:string; observed_at:string|null; spatial_scope:string; availability:string; limitations:string[]}
type Result = {knowledge_graph?:Graph; agent_trace?:Trace; coverage:{available:number;expected:number}; evidence:Evidence[]; experiments:{id:string;evidence:string[];proposal:string;limitation:string}[]; limitations:string[]; evaluated_at:string; scenario:{traffic:string;minute:number;rainfall_mm_h:number}}
const icons = {traffic:Activity,flood:Droplets,environment:Wind,energy:Zap,emergency:Shield}
const names: Record<string,string> = {traffic:'Predicted severe roads',flood:'Mean susceptibility',environment:'Modeled PM2.5',energy:'Scenario deficit',emergency:'Critical open scenarios'}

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
  return <section id="agentic" className="panel agent-workspace">
    <div className="agent-hero"><div><div className="agent-kicker"><Brain size={17}/> CROSS-MODULE RESEARCH</div><h2>Agentic command centre</h2><p>Evaluate interconnected urban scenarios across five intelligence modules.</p></div><div className="agent-hero-stat"><span>Evidence coverage</span><strong>{result?result.coverage.available+'/'+result.coverage.expected:'—'}</strong><div className="agent-meter">{Array.from({length:5},(_,i)=><i key={i} className={result&&i<result.coverage.available?'filled':''}/>)}</div></div></div>
    <fieldset disabled={busy}>
      <legend>Scenario configuration</legend>
      <label>Traffic scenario <select value={scenario} onChange={e=>setScenario(e.target.value)}>{['early_morning','morning_rush','afternoon','evening_rush','night','variable_demand'].map(s=><option key={s} value={s}>{s.replaceAll('_',' ')}</option>)}</select></label>
      <label>Replay minute <input type="number" min={1} max={235} value={minute} onChange={e=>setMinute(e.target.valueAsNumber)}/></label>
      <label>Rainfall (mm/h) <input type="number" min={0} max={300} value={rainfall} onChange={e=>setRainfall(e.target.valueAsNumber)}/></label>
      <button disabled={!Number.isInteger(minute)||minute<1||minute>235||!Number.isFinite(rainfall)||rainfall<0||rainfall>300} onClick={run}>{busy?'Evaluating…':'Evaluate scenario'} <ArrowRight size={16}/></button>
    </fieldset>
    {error && <p role="alert">{error}</p>}
    {!result && <div className="agent-empty"><Database size={24}/><p>{busy?'Collecting module evidence…':'Configure a scenario and evaluate to inspect evidence and suggested experiments.'}</p></div>}
    {result && <div aria-live="polite">
      <div className="agent-section-heading"><h3>Intelligence signals</h3><span>{result.scenario.traffic.replaceAll('_',' ')} · minute {result.scenario.minute} · {result.scenario.rainfall_mm_h} mm/h</span></div>
      <div className="agent-grid">{result.evidence.map(e=>{const Icon=icons[e.module as keyof typeof icons]??Database;return <article key={e.module} data-availability={e.availability}>
        <div className="agent-card-top"><Icon size={21}/><span className="agent-status">{e.availability}</span></div>
        <h3>{e.module}</h3><p>{names[e.module]??e.metric}</p>
        <div className="agent-value">{e.value===null?'Unavailable':e.value.toLocaleString()} <small>{e.value!==null?e.unit:''}</small></div>
        <p>{e.source_kind} · {e.source}</p>
        <details><summary>Evidence details</summary><p>{e.spatial_scope}</p><p>{e.observed_at??'No timestamp'}</p>{e.limitations.map(l=><p key={l}>{l}</p>)}</details>
      </article>})}</div>
      {result.knowledge_graph && <AgentNetwork graph={result.knowledge_graph} trace={result.agent_trace??[]}/>}
      <div className="agent-section-heading"><h3>Recommended research experiments</h3><span>{result.experiments.length} suggested</span></div>
      {!result.experiments.length && <p>No experiment triggered by available evidence.</p>}
      {result.experiments.map(e=><article key={e.id} className="agent-experiment"><Brain size={24}/><div><h4>{e.proposal}</h4><p>Evidence: {e.evidence.join(' + ')}</p><p>{e.limitation}</p></div></article>)}
      <details className="agent-audit"><summary>Evaluation metadata and limitations</summary><p>Evaluated: {result.evaluated_at}</p>{result.limitations.map(l=><p key={l}>{l}</p>)}</details>
    </div>}
    <ScenarioLab/>
    <p className="agent-notice"><Shield size={16}/> Simulation and modeled evidence only. Human review required. No autonomous dispatch or infrastructure control.</p>
  </section>
}
