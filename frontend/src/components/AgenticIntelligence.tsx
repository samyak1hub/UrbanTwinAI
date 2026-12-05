import AgentNetwork, { type Graph, type Trace } from './AgentNetwork'
import ScenarioLab from './ScenarioLab'
import { useState } from 'react'
import { Brain, Activity, Droplets, Wind, Zap, Shield, ArrowRight, Database } from 'lucide-react'
import './AgenticIntelligence.css'

type Evidence = {module:string; metric:string; value:number|null; unit:string; source:string; source_kind:string; observed_at:string|null; spatial_scope:string; availability:string; limitations:string[]}
type Impact = {status:string; matched_roads?:number; traffic_roads?:number; unavailable_roads?:number; mean_baseline_speed_kmh?:number|null; mean_scenario_speed_kmh?:number|null; mean_speed_reduction_kmh?:number|null; limitation:string}
type Result = {mobility_impact?:Impact;knowledge_graph?:Graph; agent_trace?:Trace; coverage:{available:number;expected:number}; evidence:Evidence[]; experiments:{id:string;evidence:string[];proposal:string;limitation:string}[]; limitations:string[]; evaluated_at:string; scenario:{traffic:string;minute:number;rainfall_mm_h:number;duration_minutes?:number;runoff_coefficient?:number;drainage_mm_h?:number;maximum_speed_reduction?:number}}
const icons = {traffic:Activity,flood:Droplets,environment:Wind,energy:Zap,emergency:Shield}
const names: Record<string,string> = {traffic:'Predicted severe roads',flood:'Mean susceptibility',environment:'Modeled PM2.5',energy:'Scenario deficit',emergency:'Critical open scenarios'}

export default function AgenticIntelligence() {
  const [scenario,setScenario] = useState('morning_rush')
  const [minute,setMinute] = useState(60)
  const [rainfall,setRainfall] = useState(50)
  const [duration,setDuration] = useState(120)
  const [runoff,setRunoff] = useState(.8)
  const [drainage,setDrainage] = useState(10)
  const [stress,setStress] = useState(.5)
  const valid = [[duration,1,1440],[runoff,0,1],[drainage,0,300],[stress,0,.9]].every(([v,min,max])=>Number.isFinite(v)&&v>=min&&v<=max)
  const [result,setResult] = useState<Result|null>(null)
  const [busy,setBusy] = useState(false)
  const [error,setError] = useState('')
  async function run() {
    setBusy(true); setError(''); setResult(null)
    try {
      const params = new URLSearchParams({traffic_scenario:scenario,minute:String(minute),rainfall:String(rainfall),duration_minutes:String(duration),runoff_coefficient:String(runoff),drainage_mm_h:String(drainage),maximum_speed_reduction:String(stress)})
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
      <label>Rainfall duration (min) <input type="number" min={1} max={1440} value={duration} onChange={e=>setDuration(e.target.valueAsNumber)}/></label>
      <label>Runoff coefficient <input type="number" min={0} max={1} step={.05} value={runoff} onChange={e=>setRunoff(e.target.valueAsNumber)}/></label>
      <label>Drainage capacity (mm/h) <input type="number" min={0} max={300} value={drainage} onChange={e=>setDrainage(e.target.valueAsNumber)}/></label>
      <label>Maximum assumed speed reduction (%) <input type="number" min={0} max={90} step={5} value={stress*100} onChange={e=>setStress(e.target.valueAsNumber/100)}/></label>
      <button disabled={!valid||!Number.isInteger(minute)||minute<1||minute>235||!Number.isFinite(rainfall)||rainfall<0||rainfall>300} onClick={run}>{busy?'Evaluating…':'Evaluate scenario'} <ArrowRight size={16}/></button>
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
      {result.mobility_impact && <article className="agent-experiment mobility-impact"><Droplets size={24}/><div>
        <h3>Flood and mobility impact</h3>
        <p>Evaluated assumptions: {result.scenario.duration_minutes} min · runoff {result.scenario.runoff_coefficient} · drainage {result.scenario.drainage_mm_h} mm/h · maximum reduction {Math.round((result.scenario.maximum_speed_reduction??0)*100)}%</p>
        {result.mobility_impact.status==='available' ? <>
          <div className="mobility-kpis"><div><span>Matched roads</span><strong>{result.mobility_impact.matched_roads} / {result.mobility_impact.traffic_roads}</strong></div><div><span>Coverage</span><strong>{result.mobility_impact.traffic_roads ? ((result.mobility_impact.matched_roads??0)/result.mobility_impact.traffic_roads*100).toFixed(1)+'%' : 'Unavailable'}</strong></div><div><span>Hypothetical speed reduction</span><strong>{(result.mobility_impact.mean_baseline_speed_kmh??0)>0 && typeof result.mobility_impact.mean_speed_reduction_kmh==='number' ? (100*result.mobility_impact.mean_speed_reduction_kmh/result.mobility_impact.mean_baseline_speed_kmh!).toFixed(1)+'%' : 'Unavailable'}</strong></div></div>
          <meter aria-label="Matched road coverage" min={0} max={result.mobility_impact.traffic_roads||1} value={result.mobility_impact.matched_roads??0}/>
          {typeof result.mobility_impact.mean_baseline_speed_kmh==='number' && typeof result.mobility_impact.mean_scenario_speed_kmh==='number' && <figure className="mobility-chart" aria-label="Matched-road average speed comparison">
            <figcaption>Average speed on matched roads (km/h)</figcaption>
            {[{label:'Baseline',value:result.mobility_impact.mean_baseline_speed_kmh},{label:'Flood stress scenario',value:result.mobility_impact.mean_scenario_speed_kmh}].map(item=><div key={item.label}><label>{item.label}: <strong>{item.value.toFixed(2)} km/h</strong><br/><meter aria-label={item.label+' average speed'} min={0} max={Math.max(1,result.mobility_impact?.mean_baseline_speed_kmh??0,result.mobility_impact?.mean_scenario_speed_kmh??0)} value={item.value}/></label></div>)}
          </figure>}
          <p>Mean hypothetical speed reduction: <strong>{result.mobility_impact.mean_speed_reduction_kmh?.toFixed(2)??'Unavailable'} km/h</strong></p>
          <p>Unmatched roads: {result.mobility_impact.unavailable_roads}</p>
        </> : <p>Matched-road evidence unavailable for this scenario.</p>}
        <p>{result.mobility_impact.limitation}</p>
      </div></article>}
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
