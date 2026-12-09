from __future__ import annotations

import hashlib
import json
from copy import deepcopy
from decimal import Decimal, ROUND_HALF_UP
from typing import Any


SOURCE = {
    "publisher": "Comptroller and Auditor General of India",
    "report_title": "Performance Audit on Construction of Major Bridges in Madhya Pradesh by Public Works Department",
    "report_period": "2015-16 to 2019-20",
    "report_page_url": "https://cag.gov.in/en/audit-report/details/119606",
    "report_pdf_url": "https://d1jmc0u14z2tmp.cloudfront.net/uploads/download_audit_report/2023/Report-of-the-Comptroller-and-Auditor-General-of-India-on-Performance-Audit-on-Construction-of-Major-Bridges-in-Madhya-Pradesh-by-Public-Works-Department-065ca0d54de6677.41851407.pdf",
    "case_locator": "Nagar Ghat case, PDF pages 21-22",
}

EVIDENCE_INPUTS = {
    "project": "High Level Bridge at Nagar Ghat",
    "location": "Indore Division, Madhya Pradesh",
    "award_cost_crore": "17.68",
    "revised_estimate_crore": "46.53",
    "paid_before_redesign_crore": "10.62",
    "work_complete_before_redesign_pct": "60",
    "initial_hfl_m": "175.00",
    "observed_flood_level_m": "176.45",
    "corrected_hfl_m": "182.84",
    "reported_delay_years": "5",
    "portfolio_works_audited": "72",
    "portfolio_works_delayed": "63",
}

CONTROL_INPUTS = {
    "verified_historical_discharge_data": False,
    "hydrology_based_hfl_approved": False,
    "general_arrangement_drawing_approved_against_validated_hfl": False,
}


def _round(value: Decimal, places: str) -> float:
    return float(value.quantize(Decimal(places), rounding=ROUND_HALF_UP))


def _calculate_replay() -> dict[str, Any]:
    facts = {key: Decimal(value) for key, value in EVIDENCE_INPUTS.items() if key not in {"project", "location"}}
    award = facts["award_cost_crore"]
    revised = facts["revised_estimate_crore"]
    increase = revised - award

    gates = [
        {
            "id": "G-01",
            "prerequisite": "Verified historical discharge data",
            "evidence_state": CONTROL_INPUTS["verified_historical_discharge_data"],
            "downstream_work": "Hydrology design basis",
        },
        {
            "id": "G-02",
            "prerequisite": "Hydrology-based high flood level approved",
            "evidence_state": CONTROL_INPUTS["hydrology_based_hfl_approved"],
            "downstream_work": "Bridge levels and substructure design",
        },
        {
            "id": "G-03",
            "prerequisite": "GAD approved against validated HFL",
            "evidence_state": CONTROL_INPUTS["general_arrangement_drawing_approved_against_validated_hfl"],
            "downstream_work": "Foundation and substructure release",
        },
    ]
    unresolved = [gate["id"] for gate in gates if not gate["evidence_state"]]
    for gate in gates:
        gate["result"] = "PASS" if gate["evidence_state"] else "HOLD"

    return {
        "facts": {
            "project": EVIDENCE_INPUTS["project"],
            "location": EVIDENCE_INPUTS["location"],
            **{key: float(value) for key, value in facts.items()},
        },
        "calculated": {
            "cost_increase_crore": _round(increase, "0.01"),
            "cost_growth_pct": _round(increase / award * 100, "0.1"),
            "initial_hfl_correction_m": _round(facts["corrected_hfl_m"] - facts["initial_hfl_m"], "0.01"),
            "observed_flood_above_initial_hfl_m": _round(facts["observed_flood_level_m"] - facts["initial_hfl_m"], "0.01"),
            "paid_share_of_award_pct": _round(facts["paid_before_redesign_crore"] / award * 100, "0.1"),
            "portfolio_delay_rate_pct": _round(facts["portfolio_works_delayed"] / facts["portfolio_works_audited"] * 100, "0.1"),
        },
        "release_control": {
            "decision": "HOLD" if unresolved else "RELEASE",
            "unresolved_critical_gates": unresolved,
            "message": f"{len(unresolved)} critical prerequisites unresolved; do not release foundation or substructure work.",
            "gates": gates,
        },
        "calculation_trace": [
            "Cost increase = ₹46.53 cr − ₹17.68 cr = ₹28.85 cr",
            "Cost growth = ₹28.85 cr ÷ ₹17.68 cr × 100 = 163.2%",
            "HFL correction = 182.84 m − 175.00 m = 7.84 m",
            "Portfolio delay rate = 63 ÷ 72 × 100 = 87.5%",
        ],
    }


def _fingerprint(payload: dict[str, Any]) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def nagar_ghat_case_study() -> dict[str, Any]:
    """Return a versioned, deterministic replay of the published Nagar Ghat evidence."""
    runs = [_calculate_replay() for _ in range(3)]
    fingerprints = [_fingerprint(run) for run in runs]
    replay = deepcopy(runs[0])
    replay.update(
        {
            "case_id": "NG-CAG-v1",
            "title": "Nagar Ghat bridge: evidence-to-control replay",
            "source": SOURCE,
            "consistency": {
                "executions": len(runs),
                "all_outputs_identical": len(set(fingerprints)) == 1,
                "calculation_fingerprint": fingerprints[0],
                "method": "Same versioned evidence and deterministic control rules executed three times.",
            },
            "warnings": [
                {
                    "severity": "Critical",
                    "signal": "Design basis incomplete",
                    "evidence": "Historical discharge data and a hydrology-based HFL were not available to the replay gates.",
                    "action": "Hold downstream work until the design basis is independently verified and approved.",
                },
                {
                    "severity": "Critical",
                    "signal": "Cost exposure materialized",
                    "evidence": "The published revised estimate is ₹28.85 crore above the award value (163.2%).",
                    "action": "Rebaseline cost and schedule only after the controlled design change is approved.",
                },
                {
                    "severity": "High",
                    "signal": "Late discovery exposure",
                    "evidence": "The audit records about 60% work complete before redesign.",
                    "action": "Place validation gates before irreversible foundation and substructure expenditure.",
                },
            ],
            "timeline": [
                {"date": "Jun 2016", "event": "Initial survey and investigation", "kind": "baseline"},
                {"date": "Jul 2017", "event": "Work awarded for ₹17.68 crore", "kind": "baseline"},
                {"date": "Aug 2020", "event": "Flood reached 176.45 m; work stopped", "kind": "warning"},
                {"date": "Sep 2020", "event": "Discharge data obtained; HFL recalculated to 182.84 m", "kind": "warning"},
                {"date": "Feb 2021", "event": "Bridge redesign recorded after about 60% completion", "kind": "impact"},
                {"date": "Mar 2021", "event": "Revised estimate submitted for ₹46.53 crore", "kind": "impact"},
            ],
            "boundaries": [
                "This replay tests BuildOpt's deterministic project-control logic, not bridge structural or hydrology design.",
                "The HOLD result is a counterfactual control signal based on conditions documented by the audit; it is not proof that all delay or cost increase would have been avoided.",
                "No savings figure is claimed. Published outcomes remain clearly separated from BuildOpt-calculated arithmetic and replay decisions.",
            ],
        }
    )
    return replay
