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

