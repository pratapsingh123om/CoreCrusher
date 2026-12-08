from __future__ import annotations

import time

try:
    from ortools.sat.python import cp_model
except (ImportError, OSError):  # Native DLLs may be blocked on managed Windows hosts.
    cp_model = None


def _serial_schedule_generation(activities: list[dict], labour_capacity: int, equipment_capacity: int, started: float) -> dict:
    """Deterministic feasible fallback; it deliberately makes no optimality claim."""
    unscheduled = {a["id"]: a for a in activities}
    running: list[tuple[int, dict, int]] = []
    completed: set[str] = set()
    scheduled: list[dict] = []
    day = 0
    while unscheduled or running:
        finished = [entry for entry in running if entry[0] <= day]
        for _, activity, _ in finished:
            completed.add(activity["id"])
        running = [entry for entry in running if entry[0] > day]
        labour_used = sum(a[1]["labour"] for a in running)
        equipment_used = sum(a[1]["equipment"] for a in running)
        eligible = sorted(
            (a for a in unscheduled.values() if set(a.get("predecessors", [])) <= completed),
            key=lambda a: (-a["duration"], a["id"]),
        )
        for activity in eligible:
            if labour_used + activity["labour"] <= labour_capacity and equipment_used + activity["equipment"] <= equipment_capacity:
                finish = day + activity["duration"]
                scheduled.append({**activity, "optimized_start": day, "optimized_finish": finish})
                running.append((finish, activity, day))
                labour_used += activity["labour"]; equipment_used += activity["equipment"]
                del unscheduled[activity["id"]]
        if running:
            day = min(end for end, _, _ in running)
        elif unscheduled:
            return {"solver": "Deterministic serial schedule generation fallback", "status": "INFEASIBLE", "feasible": False, "objective": "Find a resource-feasible precedence schedule", "duration_days": None, "objective_bound": None, "optimality_gap_pct": None, "runtime_seconds": round(time.perf_counter()-started, 4), "constraints": {"labour_capacity": labour_capacity, "equipment_capacity": equipment_capacity, "precedence": True}, "activities": [], "note": "An activity demand exceeds available capacity or the network is invalid."}
    return {
        "solver": "Deterministic serial schedule generation fallback", "status": "FEASIBLE_NOT_PROVEN_OPTIMAL", "feasible": True,
        "objective": "Minimize project makespan under cumulative labour and equipment limits",
        "duration_days": max((a["optimized_finish"] for a in scheduled), default=0), "objective_bound": None,
        "optimality_gap_pct": None, "runtime_seconds": round(time.perf_counter()-started, 4),
        "constraints": {"labour_capacity": labour_capacity, "equipment_capacity": equipment_capacity, "precedence": True},
        "activities": scheduled,
        "note": "OR-Tools native runtime was unavailable on this host; this schedule is feasible but not claimed optimal. The Vercel Linux runtime uses CP-SAT.",
    }


def optimize_resources(activities: list[dict], labour_capacity: int, equipment_capacity: int) -> dict:
    started = time.perf_counter()
    if cp_model is None:
        return _serial_schedule_generation(activities, labour_capacity, equipment_capacity, started)
    horizon = sum(a["duration"] for a in activities)
    model = cp_model.CpModel()
    starts, ends, intervals = {}, {}, {}
    for a in activities:
        starts[a["id"]] = model.new_int_var(0, horizon, f"start_{a['id']}")
        ends[a["id"]] = model.new_int_var(0, horizon, f"end_{a['id']}")
        intervals[a["id"]] = model.new_interval_var(starts[a["id"]], a["duration"], ends[a["id"]], f"interval_{a['id']}")
    for a in activities:
        for pred in a.get("predecessors", []):
            model.add(starts[a["id"]] >= ends[pred] + a.get("lag", 0))
    model.add_cumulative(list(intervals.values()), [a["labour"] for a in activities], labour_capacity)
    model.add_cumulative(list(intervals.values()), [a["equipment"] for a in activities], equipment_capacity)
    makespan = model.new_int_var(0, horizon, "makespan")
    model.add_max_equality(makespan, list(ends.values()))
    model.minimize(makespan)
    solver = cp_model.CpSolver(); solver.parameters.max_time_in_seconds = 4.0; solver.parameters.num_search_workers = 8
    status = solver.solve(model)
    status_name = solver.status_name(status)
    feasible = status in (cp_model.OPTIMAL, cp_model.FEASIBLE)
    scheduled = []
    if feasible:
        for a in activities:
            scheduled.append({**a, "optimized_start": solver.value(starts[a["id"]]), "optimized_finish": solver.value(ends[a["id"]])})
    objective = solver.objective_value if feasible else None
    bound = solver.best_objective_bound if feasible else None
    gap = None if not feasible or objective == 0 else max(0, (objective - bound) / objective * 100)
    return {
        "solver": "Google OR-Tools CP-SAT", "status": status_name, "feasible": feasible,
        "objective": "Minimize project makespan under cumulative labour and equipment limits",
        "duration_days": int(objective) if objective is not None else None,
        "objective_bound": round(bound, 2) if bound is not None else None,
        "optimality_gap_pct": round(gap, 3) if gap is not None else None,
        "runtime_seconds": round(time.perf_counter() - started, 4),
        "constraints": {"labour_capacity": labour_capacity, "equipment_capacity": equipment_capacity, "precedence": True},
        "activities": scheduled,
    }

