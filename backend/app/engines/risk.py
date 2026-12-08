from __future__ import annotations

import numpy as np

from app.engines.scheduling import calculate_cpm


def monte_carlo(activities: list[dict], baseline_cost: float, budget: float, deadline: int, iterations: int = 1000, seed: int = 42) -> dict:
    rng = np.random.default_rng(seed)
    durations = np.empty(iterations); costs = np.empty(iterations)
    material_factors = rng.triangular(0.94, 1.04, 1.22, iterations)
    productivity_factors = rng.triangular(0.82, 1.0, 1.10, iterations)
    delay_days = rng.triangular(0, 5, 24, iterations)
    for i in range(iterations):
        sampled = []
        for a in activities:
            sampled_duration = rng.triangular(a["optimistic"], a["most_likely"], a["pessimistic"]) / productivity_factors[i]
            sampled.append({**a, "duration": max(1, int(round(sampled_duration)))})
        durations[i] = calculate_cpm(sampled)["project_duration_days"] + delay_days[i]
        labour_effect = 1 + max(0, 1 / productivity_factors[i] - 1) * 0.28
        costs[i] = baseline_cost * (0.58 * material_factors[i] + 0.42 * labour_effect) * (1 + delay_days[i] * 0.0008)
    pct = lambda values, p: round(float(np.percentile(values, p)), 2)
    sensitivity = [
        {"factor": "Material price", "correlation": round(float(np.corrcoef(material_factors, costs)[0, 1]), 3)},
        {"factor": "Labour productivity", "correlation": round(float(np.corrcoef(productivity_factors, costs)[0, 1]), 3)},
        {"factor": "Procurement/weather delay", "correlation": round(float(np.corrcoef(delay_days, durations)[0, 1]), 3)},
    ]
    duration_hist, duration_edges = np.histogram(durations, bins=16)
    cost_hist, cost_edges = np.histogram(costs / 1_000_000, bins=16)
    return {
        "iterations": iterations, "seed": seed,
        "expected_duration_days": round(float(durations.mean()), 2), "expected_cost": round(float(costs.mean()), 2),
        "p50_duration": pct(durations, 50), "p80_duration": pct(durations, 80), "p90_duration": pct(durations, 90),
        "p50_cost": pct(costs, 50), "p80_cost": pct(costs, 80), "p90_cost": pct(costs, 90),
        "budget_overrun_probability_pct": round(float((costs > budget).mean() * 100), 1),
        "schedule_overrun_probability_pct": round(float((durations > deadline).mean() * 100), 1),
        "recommended_contingency": round(max(0, np.percentile(costs, 80) - baseline_cost), 2),
        "duration_distribution": [{"bin": round(float(duration_edges[i]), 1), "frequency": int(duration_hist[i])} for i in range(len(duration_hist))],
        "cost_distribution": [{"bin": round(float(cost_edges[i]), 1), "frequency": int(cost_hist[i])} for i in range(len(cost_hist))],
        "sensitivity": sensitivity,
        "assumptions": ["Triangular input distributions; uncertain inputs are sampled independently.", "Resource-constrained optimization is held fixed during simulation; CPM is recomputed each iteration.", "Probabilities are conditional on this synthetic model and are not real-world guarantees."],
    }

