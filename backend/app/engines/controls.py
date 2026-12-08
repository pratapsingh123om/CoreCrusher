from __future__ import annotations


def earned_value(bac: float, planned_pct: float = 48, earned_pct: float = 43, actual_cost_pct: float = 46) -> dict:
    pv = bac * planned_pct / 100; ev = bac * earned_pct / 100; ac = bac * actual_cost_pct / 100
    cpi = ev / ac if ac else None; spi = ev / pv if pv else None
    eac = bac / cpi if cpi else None
    return {
        "reporting_period": "Month 6", "planned_progress_pct": planned_pct, "physical_progress_pct": earned_pct,
        "pv": round(pv, 2), "ev": round(ev, 2), "ac": round(ac, 2), "bac": round(bac, 2),
        "cv": round(ev - ac, 2), "sv": round(ev - pv, 2), "cpi": round(cpi, 3) if cpi else None,
        "spi": round(spi, 3) if spi else None, "eac": round(eac, 2) if eac else None,
        "etc": round(eac - ac, 2) if eac else None, "vac": round(bac - eac, 2) if eac else None,
        "note": "SPI is a monetary earned-value indicator and is not a direct calendar-delay estimate.",
    }


def monthly_cashflow(total_cost: float, months: int = 12) -> list[dict]:
    weights = [0.03, 0.06, 0.10, 0.12, 0.14, 0.15, 0.13, 0.10, 0.07, 0.05, 0.03, 0.02]
    cumulative = 0.0; rows = []
    for i, weight in enumerate(weights[:months], 1):
        planned = total_cost * weight; actual = planned * (1.03 if i <= 6 else 0)
        cumulative += planned
        rows.append({"month": f"M{i}", "planned": round(planned, 2), "actual": round(actual, 2) if i <= 6 else None, "cumulative": round(cumulative, 2)})
    return rows

