export type Project = {
  name: string; building_type: string; location: string; floors: number; floor_length_m: number; floor_width_m: number;
  structural_system: string; methodology: string; start_date: string; target_days: number; budget_inr: number;
  workday_hours: number; working_days_per_week: number; labour_capacity: number; equipment_capacity: number;
  contingency_pct: number; currency: 'INR'; built_up_area_m2: number; data_classification: string
}
export type Quantity = { code: string; component: string; unit: string; quantity: number; formula: string; assumption: string }
export type BoqItem = { item_code: string; description: string; unit: string; quantity: number; direct_unit_cost: number; total_cost: number; rate_source: string }
export type Activity = { id: string; wbs: string; description: string; duration: number; es: number; ef: number; ls: number; lf: number; total_float: number; critical: boolean; labour: number; direct_cost: number; progress_pct: number; optimized_start?: number; optimized_finish?: number }
export type Result = {
  project: Project;
  quantities: { items: Quantity[]; summary: Record<string, number>; disclaimer: string };
  boq: { items: BoqItem[]; totals: Record<string, number>; pareto: { item: string; cost: number; cumulative_pct: number }[]; assumptions: string[] };
  schedule: { activities: Activity[]; project_duration_days: number; critical_path: string[]; critical_count: number };
  optimization: { solver: string; status: string; feasible: boolean; objective: string; duration_days: number; objective_bound: number | null; optimality_gap_pct: number | null; runtime_seconds: number; constraints: Record<string, number | boolean>; activities: Activity[]; note?: string };
  risk: { iterations: number; seed: number; expected_duration_days: number; expected_cost: number; p50_duration: number; p80_duration: number; p90_duration: number; p50_cost: number; p80_cost: number; p90_cost: number; budget_overrun_probability_pct: number; schedule_overrun_probability_pct: number; recommended_contingency: number; duration_distribution: {bin:number;frequency:number}[]; sensitivity:{factor:string;correlation:number}[]; assumptions:string[] };
  evm: Record<string, number | string | null>;
  cashflow: { month: string; planned: number; actual: number | null; cumulative: number }[];
  scenarios: { name: string; total_cost: number; duration_days: number; peak_labour: number; budget_risk: string; schedule_risk: string }[];
  recommendations: { priority: string; problem: string; evidence: string; action: string; estimated_impact: string; assumption: string }[]
}

export type EvidenceCaseStudy = {
  case_id: string;
  title: string;
  source: { publisher: string; report_title: string; report_period: string; report_page_url: string; report_pdf_url: string; case_locator: string };
  facts: { project: string; location: string; award_cost_crore: number; revised_estimate_crore: number; paid_before_redesign_crore: number; work_complete_before_redesign_pct: number; initial_hfl_m: number; observed_flood_level_m: number; corrected_hfl_m: number; reported_delay_years: number; portfolio_works_audited: number; portfolio_works_delayed: number };
  calculated: { cost_increase_crore: number; cost_growth_pct: number; initial_hfl_correction_m: number; observed_flood_above_initial_hfl_m: number; paid_share_of_award_pct: number; portfolio_delay_rate_pct: number };
  release_control: { decision: 'HOLD'|'RELEASE'; unresolved_critical_gates: string[]; message: string; gates: { id: string; prerequisite: string; evidence_state: boolean; downstream_work: string; result: 'HOLD'|'PASS' }[] };
  calculation_trace: string[];
  consistency: { executions: number; all_outputs_identical: boolean; calculation_fingerprint: string; method: string };
  warnings: { severity: string; signal: string; evidence: string; action: string }[];
  timeline: { date: string; event: string; kind: string }[];
  boundaries: string[];
}

