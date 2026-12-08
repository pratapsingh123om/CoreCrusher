from datetime import date

import pytest

from app.engines.controls import earned_value
from app.engines.estimation import quantity_takeoff
from app.engines.risk import monte_carlo
from app.engines.scheduling import calculate_cpm, demonstration_activities
from app.schemas import ProjectInput


def test_quantity_takeoff_is_positive_and_scales():
    small = quantity_takeoff(ProjectInput(floors=3))
    large = quantity_takeoff(ProjectInput(floors=5))
    assert all(row["quantity"] > 0 for row in small["items"])
    assert large["summary"]["concrete_m3"] > small["summary"]["concrete_m3"]


def test_cpm_forward_backward_pass_and_cycle_detection():
    activities = [{"id": "A", "duration": 3, "predecessors": []}, {"id": "B", "duration": 4, "predecessors": ["A"]}, {"id": "C", "duration": 2, "predecessors": ["A"]}]
    result = calculate_cpm(activities, date(2026, 1, 1))
    assert result["project_duration_days"] == 7
    assert result["critical_path"] == ["A", "B"]
    with pytest.raises(ValueError, match="Cyclic"):
        calculate_cpm([{"id": "A", "duration": 1, "predecessors": ["B"]}, {"id": "B", "duration": 1, "predecessors": ["A"]}])


def test_risk_simulation_is_reproducible():
    project = ProjectInput(floors=2)
    activities = demonstration_activities(project, 10_000_000)
    first = monte_carlo(activities, 12_000_000, 13_000_000, 250, 1000, 7)
    second = monte_carlo(activities, 12_000_000, 13_000_000, 250, 1000, 7)
    assert first["p80_cost"] == second["p80_cost"]
    assert first["p80_duration"] >= first["p50_duration"]


def test_evm_handles_cost_efficiency():
    result = earned_value(100, planned_pct=50, earned_pct=40, actual_cost_pct=50)
    assert result["cpi"] == 0.8
    assert result["eac"] == 125

