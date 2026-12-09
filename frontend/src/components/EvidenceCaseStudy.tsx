import { useQuery } from '@tanstack/react-query'
import { ArrowUpRight, BadgeCheck, CheckCircle2, ExternalLink, Fingerprint, LockKeyhole, RefreshCw, ShieldAlert } from 'lucide-react'
import { getNagarGhatCaseStudy } from '../api'
import { Card, Metric, PageTitle, Status } from './Ui'

export function EvidenceCaseStudy(){
  const query=useQuery({queryKey:['case-study','nagar-ghat'],queryFn:getNagarGhatCaseStudy})
  if(query.isLoading)return <><PageTitle eyebrow="Independent benchmark" title="Evidence Case Study" description="Loading the versioned evidence replay…"/><Card><div className="case-loading"><RefreshCw className="spin" size={18}/>Running deterministic benchmark</div></Card></>
  if(query.isError||!query.data)return <><PageTitle eyebrow="Independent benchmark" title="Evidence Case Study" description="The benchmark could not be loaded."/><div className="notice warning"><ShieldAlert size={16}/><span>{(query.error as Error)?.message||'Unknown error'}</span></div></>

  const d=query.data; const f=d.facts; const c=d.calculated
  return <>
    <PageTitle eyebrow="Independent public evidence" title="Nagar Ghat bridge replay" description="A versioned CAG case replay showing the same inputs produce the same calculations, warnings and release decision." actions={<Status tone="success"><BadgeCheck size={12}/> Reproducible</Status>}/>
    <section className="case-hero">
      <div><div className="case-kicker"><Status tone="info">{d.case_id}</Status><span>{d.source.publisher}</span></div><h2>What BuildOpt is really solving</h2><p>BuildOpt turns missing prerequisites, dependencies and published project evidence into an explicit control decision. It would not design this bridge; it would stop downstream release while the design basis remained unverified.</p><div className="case-links"><a className="btn primary" href={d.source.report_page_url} target="_blank" rel="noreferrer">Official audit page<ExternalLink size={14}/></a><a className="btn secondary" href={d.source.report_pdf_url} target="_blank" rel="noreferrer">Open source PDF<ArrowUpRight size={14}/></a></div></div>
      <div className="decision-stamp"><LockKeyhole size={24}/><small>BUILDOPT RELEASE DECISION</small><strong>{d.release_control.decision}</strong><span>{d.release_control.unresolved_critical_gates.length} critical gates unresolved</span></div>
    </section>
    <div className="metrics"><Metric label="Award value" value={`₹${f.award_cost_crore.toFixed(2)} cr`} detail="Published CAG evidence"/><Metric label="Revised estimate" value={`₹${f.revised_estimate_crore.toFixed(2)} cr`} detail={`₹${c.cost_increase_crore.toFixed(2)} cr increase`} tone="red"/><Metric label="Calculated cost growth" value={`${c.cost_growth_pct.toFixed(1)}%`} detail="Recomputed, not manually entered" tone="amber"/><Metric label="Reported delay" value={`${f.reported_delay_years} years`} detail={`${c.portfolio_delay_rate_pct}% of audited works delayed`} tone="teal"/></div>
    <div className="notice"><CheckCircle2 size={16}/><span><b>Consistency verified.</b> {d.consistency.method} All {d.consistency.executions} outputs matched.</span></div>
    <div className="grid case-grid">
      <Card title="Evidence-to-control replay" sub="Every result follows a visible prerequisite rule"><div className="gate-list">{d.release_control.gates.map(g=><div className="gate" key={g.id}><span>{g.id}</span><div><b>{g.prerequisite}</b><p>Controls: {g.downstream_work}</p></div><Status tone={g.result==='HOLD'?'danger':'success'}>{g.result}</Status></div>)}</div></Card>
      <Card title="Reproducibility proof" sub="Stable result for the versioned evidence set"><div className="proof"><Fingerprint size={30}/><div><small>CALCULATION FINGERPRINT</small><code>{d.consistency.calculation_fingerprint}</code></div></div><dl className="details"><dt>Benchmark version</dt><dd>{d.case_id}</dd><dt>Executions</dt><dd>{d.consistency.executions}</dd><dt>Outputs identical</dt><dd>{d.consistency.all_outputs_identical?'Yes — byte-stable calculation payload':'No'}</dd><dt>Random inputs</dt><dd>None</dd></dl></Card>
    </div>
    <div className="grid case-grid">
      <Card title="Calculation trace" sub="Published facts remain separate from computed values"><ol className="trace-list">{d.calculation_trace.map(x=><li key={x}>{x}</li>)}</ol></Card>
      <Card title="What the engine would flag" sub="Deterministic warnings, not retrospective promises"><div className="warning-list">{d.warnings.map(w=><div key={w.signal}><Status tone={w.severity==='Critical'?'danger':'warning'}>{w.severity}</Status><div><b>{w.signal}</b><p>{w.evidence}</p><span>{w.action}</span></div></div>)}</div></Card>
    </div>
    <Card title="Published event timeline" sub={`${d.source.report_period} audit · ${d.source.case_locator}`}><div className="case-timeline">{d.timeline.map((item,i)=><div key={item.date+item.event} className={item.kind}><span>{i+1}</span><time>{item.date}</time><p>{item.event}</p></div>)}</div></Card>
    <Card title="Claim boundary" sub="What this benchmark proves—and what it does not"><ul className="boundary-list">{d.boundaries.map(x=><li key={x}>{x}</li>)}</ul></Card>
  </>
}
