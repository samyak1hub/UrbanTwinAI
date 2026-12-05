import './AgentNetwork.css'
export type Graph = {nodes:{id:string;availability:string;value:number|null;unit:string|null}[];edges:{source:string;target:string;relationship:string;both_available:boolean}[];limitation:string}
export type Trace = {sender:string;recipient:string;metric:string;availability:string}[]
const positions:Record<string,[number,number]> = {flood:[100,150],traffic:[350,85],energy:[350,225],emergency:[620,40],environment:[620,145]}
export default function AgentNetwork({graph,trace}:{graph:Graph;trace:Trace}) {
 return <section className="agent-network"><h3>Urban knowledge graph</h3><p>Dashed arrows represent research hypotheses, not validated causal links.</p>
 <svg viewBox="0 0 740 280" role="img" aria-label="Hypothetical relationships between five urban modules">
 <defs><marker id="agent-arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8Z" fill="#769487"/></marker></defs>
 {graph.edges.map(e=>{const a=positions[e.source],b=positions[e.target];if(!a||!b)return null;return <line data-available={e.both_available} key={e.source+e.target} x1={a[0]+78} y1={a[1]} x2={b[0]-78} y2={b[1]} stroke={e.both_available?'#40765c':'#a2aaa5'} strokeWidth="2" strokeDasharray="6 5" markerEnd="url(#agent-arrow)"><title>{e.relationship}</title></line>})}
 {graph.nodes.map(n=>{const pos=positions[n.id];if(!pos)return null;return <g data-availability={n.availability} key={n.id} transform={`translate(${pos[0]},${pos[1]})`}><rect x="-78" y="-29" width="156" height="58" rx="10" fill={n.availability==='available'?'#e2efe5':'#f0f1ee'} stroke="#9eb5a5"/><text textAnchor="middle" y="-4" fontSize="14" fontWeight="600" fill="#17392f">{n.id}</text><text textAnchor="middle" y="15" fontSize="12" fill="#52695d">{n.availability}</text></g>})}
 </svg><details><summary>Relationship evidence</summary>{graph.edges.map(e=><p key={e.source+e.target}>{e.source} → {e.target}: {e.relationship} · {e.both_available?'both available':'incomplete evidence'}</p>)}</details><p>{graph.limitation}</p>
 <h3>Specialist communication monitor</h3><p>{trace.length} evidence messages in this evaluation</p><div className="agent-trace">{trace.map((m,i)=><div key={i}><strong>{m.sender} → {m.recipient}</strong><span>{m.metric}</span><span>{m.availability}</span></div>)}</div></section>
}
