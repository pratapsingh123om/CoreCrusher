from __future__ import annotations

from app.schemas import ProjectInput


RATE_LIBRARY = {
    "Q01": (420, 0.18, 0.56, 0.26),
    "Q02": (7600, 0.68, 0.25, 0.07),
    "Q03": (9800, 0.58, 0.31, 0.11),
    "Q04": (12800, 0.55, 0.34, 0.11),
    "Q05": (13200, 0.54, 0.35, 0.11),
    "Q06": (11800, 0.57, 0.34, 0.09),
    "Q07": (14200, 0.52, 0.38, 0.10),
    "Q08": (70500, 0.76, 0.19, 0.05),
    "Q09": (6900, 0.60, 0.36, 0.04),
    "Q10": (310, 0.52, 0.45, 0.03),
    "Q11": (1650, 0.69, 0.28, 0.03),
    "Q12": (235, 0.51, 0.47, 0.02),
    "Q13": (790, 0.32, 0.51, 0.17),
}


def build_boq(project: ProjectInput, quantities: dict) -> dict:
    rows = []
    material_total = labour_total = equipment_total = 0.0
    for item in quantities["items"]:
        rate, material_share, labour_share, equipment_share = RATE_LIBRARY[item["code"]]
        base = item["quantity"] * rate
        material = base * material_share
        labour = base * labour_share
        equipment = base * equipment_share
        overhead = base * 0.08
        margin = (base + overhead) * 0.05
        total = base + overhead + margin
        material_total += material
        labour_total += labour
        equipment_total += equipment
        rows.append({
            "item_code": item["code"], "description": item["component"], "unit": item["unit"],
            "quantity": item["quantity"], "material_rate": round(rate * material_share, 2),
            "labour_rate": round(rate * labour_share, 2), "equipment_rate": round(rate * equipment_share, 2),
            "direct_unit_cost": rate, "overhead": round(overhead, 2), "contractor_margin": round(margin, 2),
            "total_cost": round(total, 2), "rate_source": "BuildOpt synthetic demonstration rate library",
            "effective_date": "2026-12-01",
        })
    direct = sum(r["quantity"] * r["direct_unit_cost"] for r in rows)
    site_overhead = direct * 0.035
    transport = direct * 0.018
    contractor_margin = sum(r["contractor_margin"] for r in rows)
    item_overhead = sum(r["overhead"] for r in rows)
    subtotal = direct + item_overhead + contractor_margin + site_overhead + transport
    contingency = subtotal * project.contingency_pct / 100
    tax = (subtotal + contingency) * 0.18
    grand_total = subtotal + contingency + tax
    ranked = sorted(rows, key=lambda x: x["total_cost"], reverse=True)
    cumulative = 0.0
    pareto = []
    for row in ranked:
        cumulative += row["total_cost"]
        pareto.append({"item": row["description"], "cost": row["total_cost"], "cumulative_pct": round(cumulative / sum(r["total_cost"] for r in rows) * 100, 1)})
    return {
        "items": rows,
        "totals": {
            "direct_cost": round(direct, 2), "material_cost": round(material_total, 2),
            "labour_cost": round(labour_total, 2), "equipment_cost": round(equipment_total, 2),
            "item_overhead": round(item_overhead, 2), "site_overhead": round(site_overhead, 2),
            "transport": round(transport, 2), "contractor_margin": round(contractor_margin, 2),
            "contingency": round(contingency, 2), "tax": round(tax, 2), "grand_total": round(grand_total, 2),
            "cost_per_m2": round(grand_total / project.built_up_area_m2, 2),
            "cost_per_ft2": round(grand_total / (project.built_up_area_m2 * 10.7639), 2),
        },
        "pareto": pareto,
        "assumptions": [
            "Rates are synthetic December 2026 Delhi demonstration values, not CPWD or market quotations.",
            "Item overhead (8%), site overhead (3.5%), transport (1.8%), margin (5%), contingency and tax are applied once at the stated bases.",
        ],
    }

