from __future__ import annotations


def compare_scenarios(base_cost: float, base_duration: int, material_share: float, base_peak_labour: int) -> list[dict]:
    definitions = [
        ("Baseline", 0, 0, 0, 0),
        ("Material +10%", 10, 0, 0, 0),
        ("Material +20%", 20, 0, 0, 0),
        ("Labour availability -20%", 0, -20, 0, 0),
        ("Productivity +15%", 0, 0, 15, 0),
        ("Procurement delay", 5, -10, 0, 18),
    ]
    result = []
    for name, mat, labour, productivity, delay in definitions:
        cost = base_cost * (1 + material_share * mat / 100)
        duration_factor = (1 - productivity / 100) * (1 + max(0, -labour) / 180)
        duration = round(base_duration * duration_factor + delay)
        peak = round(base_peak_labour * (1 + labour / 100) / max(0.5, 1 + productivity / 100))
        result.append({"name": name, "total_cost": round(cost, 2), "duration_days": duration, "peak_labour": peak, "budget_risk": "High" if cost > base_cost * 1.1 else "Moderate" if cost > base_cost * 1.03 else "Low", "schedule_risk": "High" if duration > base_duration * 1.1 else "Moderate" if duration > base_duration else "Low"})
    return result

