import type { ReactNode } from 'react'
import { CircleHelp } from 'lucide-react'
export function Card({children,className='',title,sub}:{children:ReactNode;className?:string;title?:string;sub?:string}) { return <section className={`card ${className}`}>{title&&<header className="card-head"><div><h3>{title}</h3>{sub&&<p>{sub}</p>}</div></header>}{children}</section> }
export function Metric({label,value,detail,tone='blue',tip}:{label:string;value:string;detail:string;tone?:string;tip?:string}) { return <div className={`metric ${tone}`}><div className="metric-label">{label}{tip&&<span title={tip}><CircleHelp size={13}/></span>}</div><strong>{value}</strong><small>{detail}</small></div> }
export function PageTitle({eyebrow,title,description,actions}:{eyebrow:string;title:string;description:string;actions?:ReactNode}) { return <div className="page-title"><div><span>{eyebrow}</span><h1>{title}</h1><p>{description}</p></div>{actions&&<div className="page-actions">{actions}</div>}</div> }
export function Status({children,tone='neutral'}:{children:ReactNode;tone?:string}) { return <span className={`status ${tone}`}>{children}</span> }

