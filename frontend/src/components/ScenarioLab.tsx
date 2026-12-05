import { useState } from 'react'
import './ScenarioLab.css'

const modules = ['flood','traffic','environment','energy','emergency']
type Cascade = {origin:string; input_stress:number; transfer:number; scores:Record<string,number>; limitation:string; paths:{source:string;target:string;relationship:string;transferred_stress:number}[]}

export default function ScenarioLab() {
  const [origin,setOrigin] = useState('flood')
  const [stress,setStress] = useState(80)
  const [transfer,setTransfer] = useState(50)
  const [result,setResult] = useState<Cascade|null>(null)
  const [busy,setBusy] = useState(false)
  const [error,setError] = useState('')
  async function evaluate() {
    setBusy(true); setError(''); setResult(null)
    try {
      const params = new URLSearchParams({origin,stress:String(stress/100),transfer:String(transfer/100)})
      const response = await fetch('/api/v1/agentic/cascade?'+params,{signal:AbortSignal.timeout(15000)})
      if (!response.ok) throw new Error('Unavailable')
      setResult(await response.json() as Cascade)
    } catch { setError('Scenario calculation unavailable. Please retry.') }
    finally { setBusy(false) }
  }
  return <section className="cascade-lab">
    <header><span>WHAT-IF RESEARCH</span><h3>Urban Scenario Lab</h3><p>Explore hypothetical stress propagation across connected city systems.</p></header>
    <fieldset disabled={busy}>
      <legend>Experiment parameters</legend>
      <label>Origin module<select value={origin} onChange={e=>{setOrigin(e.target.value);setResult(null)}}>{modules.map(m=><option key={m}>{m}</option>)}</select></label>
      <label>Initial stress: {stress}%<input type="range" min="0" max="100" value={stress} onChange={e=>{setStress(Number(e.target.value));setResult(null)}}/></label>
      <label>Assumed transfer: {transfer}%<input type="range" min="0" max="100" value={transfer} onChange={e=>{setTransfer(Number(e.target.value));setResult(null)}}/></label>
      <button onClick={evaluate}>{busy?'Calculating…':'Run experiment'}</button>
    </fieldset>
    {error && <p role="alert">{error}</p>}
    {result && <div aria-live="polite"><h4>Hypothetical stress index</h4><div className="cascade-bars">{modules.map(m=><div key={m}><div className="cascade-label"><strong>{m}</strong><span>{(result.scores[m]*100).toFixed(1)} / 100</span></div><progress max={1} value={result.scores[m]} aria-label={m+' stress index'}/></div>)}</div><h4>Propagation pathways</h4>{result.paths.length?<div className="cascade-bars">{result.paths.map(p=><article key={p.source+'-'+p.target} className="agent-experiment"><div style={{width:'100%',minWidth:0}}><div className="cascade-label"><strong>{p.source} → {p.target}</strong><span>{(p.transferred_stress*100).toFixed(1)} / 100</span></div><progress max={1} value={p.transferred_stress} aria-label={p.source+' to '+p.target+' transferred stress'}/><p>{p.relationship}</p></div></article>)}</div>:<p>No propagated stress.</p>}<p>{result.limitation}</p></div>}
    <p className="cascade-note">Research sensitivity experiment only. Scores are not actual damage, risk probabilities or operational instructions.</p>
  </section>
}
