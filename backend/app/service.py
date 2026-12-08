from __future__ import annotations

from functools import lru_cache

from app.engines.controls import earned_value, monthly_cashflow
from app.engines.costing import build_boq
from app.engines.estimation import quantity_takeoff
from app.engines.optimization import optimize_resources
from app.engines.risk import monte_carlo
from app.engines.scenarios import compare_scenarios
from app.engines.scheduling import calculate_cpm, demonstration_activities
from app.schemas import ProjectInput


def recommendations(evm: dict, risk: dict, schedule: dict, optimization: dict, boq: dict) -> list[dict]:
    items = []
    if evm["cpi"] and evm["cpi"] < 1:
        items.append({"priority": "High", "problem": "Cost efficiency below plan", "evidence": f"CPI is {evm['cpi']:.3f}; forecast EAC is ₹{evm['eac']/1_000_000:.1f}M.", "action": "Review the three largest BOQ cost drivers and freeze non-critical scope changes.", "estimated_impact": f"Recovering CPI to 1.00 would avoid approximately ₹{max(0, evm['eac']-evm['bac'])/1_000_000:.1f}M forecast overrun.", "assumption": "Current cost-efficiency forecasting basis."})
    if evm["spi"] and evm["spi"] < 1:
        items.append({"priority": "High", "problem": "Earned progress is behind the cost baseline", "evidence": f"SPI is {evm['spi']:.3f}; {schedule['critical_count']} activities have zero total float.", "action": "Protect crews on critical RCC and close-out activities; update remaining-duration estimates weekly.", "estimated_impact": "Reduces further erosion of critical-path dates; impact requires a rescheduled progress update.", "assumption": "SPI is not converted directly to calendar delay."})
    if risk["budget_overrun_probability_pct"] >= 20:
        items.append({"priority": "Medium", "problem": "Modelled budget exposure exceeds threshold", "evidence": f"Budget overrun probability is {risk['budget_overrun_probability_pct']:.1f}% and P80 contingency is ₹{risk['recommended_contingency']/1_000_000:.1f}M.", "action": "Hold a risk-based contingency at P80 and monitor reinforcement and concrete price movements.", "estimated_impact": "Raises modeled funding coverage to the P80 cost level.", "assumption": "Independent triangular risk inputs; synthetic demonstration model."})
    if optimization.get("duration_days", 0) > schedule["project_duration_days"]:
        items.append({"priority": "Medium", "problem": "Resource limits extend the unconstrained CPM plan", "evidence": f"CPM is {schedule['project_duration_days']} days versus {optimization['duration_days']} resource-feasible days.", "action": "Use the optimized start dates or increase the constrained labour/equipment pools after a marginal-cost review.", "estimated_impact": f"Acknowledges a {optimization['duration_days']-schedule['project_duration_days']}-day feasibility gap.", "assumption": "Cumulative resource limits and finish-to-start precedence."})
    top = boq["pareto"][0]
    items.append({"priority": "Watch", "problem": "Cost concentration in a major work package", "evidence": f"{top['item']} is the largest BOQ driver at ₹{top['cost']/1_000_000:.1f}M.", "action": "Obtain three comparable quotations and run rate sensitivity before award.", "estimated_impact": f"A 5% rate reduction saves roughly ₹{top['cost'] * 0.05 / 1_000_000:.1f}M.", "assumption": "Quantity remains unchanged."})
    return items


def calculate_project(project: ProjectInput, risk_iterations: int = 1000, seed: int = 42) -> dict:
    quantities = quantity_takeoff(project)
    boq = build_boq(project, quantities)
    activities = demonstration_activities(project, boq["totals"]["direct_cost"])
    schedule = calculate_cpm(activities, project.start_date)
    optimization = optimize_resources(schedule["activities"], project.labour_capacity, project.equipment_capacity)
    risk = monte_carlo(activities, boq["totals"]["grand_total"], project.budget_inr, project.target_days, risk_iterations, seed)
    evm = earned_value(boq["totals"]["grand_total"])
    material_share = boq["totals"]["material_cost"] / max(1, boq["totals"]["direct_cost"])
    scenarios = compare_scenarios(boq["totals"]["grand_total"], optimization["duration_days"] or schedule["project_duration_days"], material_share, project.labour_capacity)
    recs = recommendations(evm, risk, schedule, optimization, boq)
    return {
        "project": {**project.model_dump(mode="json"), "built_up_area_m2": project.built_up_area_m2, "data_classification": "Synthetic, reproducible demonstration dataset"},
        "quantities": quantities, "boq": boq, "schedule": schedule, "optimization": optimization,
        "risk": risk, "evm": evm, "cashflow": monthly_cashflow(boq["totals"]["grand_total"]),
        "scenarios": scenarios, "recommendations": recs,
    }


@lru_cache(maxsize=1)
def demo_result() -> dict:
    return calculate_project(ProjectInput())

