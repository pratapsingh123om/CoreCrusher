import type { EvidenceCaseStudy, Project, Result } from './types'
export const API_URL = import.meta.env.VITE_API_URL || ''
async function checked<T>(request: Promise<Response>): Promise<T> { const response = await request; if (!response.ok) throw new Error((await response.json().catch(() => ({}))).detail || `Request failed: ${response.status}`); return response.json() }
export const getDemo = () => checked<Result>(fetch(`${API_URL}/api/demo`))
export const getNagarGhatCaseStudy = () => checked<EvidenceCaseStudy>(fetch(`${API_URL}/api/case-studies/nagar-ghat`))
export const calculate = (project: Omit<Project, 'built_up_area_m2'|'data_classification'>) => checked<Result>(fetch(`${API_URL}/api/calculate`, { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(project) }))

