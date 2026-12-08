from __future__ import annotations

from collections import defaultdict, deque
from datetime import timedelta

from app.schemas import ProjectInput


def demonstration_activities(project: ProjectInput, total_direct_cost: float) -> list[dict]:
    raw = [
        ("A01", "1.1", "Mobilization and temporary works", 5, [], 10, 1),
        ("A02", "1.2", "Survey and setting out", 3, ["A01"], 5, 0),
        ("A03", "2.1", "Excavation", 8, ["A02"], 14, 2),
        ("A04", "2.2", "PCC and footing preparation", 5, ["A03"], 12, 1),
        ("A05", "2.3", "Footing reinforcement and RCC", 10, ["A04"], 20, 2),
        ("A06", "2.4", "Plinth beams and backfill", 8, ["A05"], 18, 2),
    ]
    previous_frame = "A06"
    counter = 7
    floor_finishes = []
    for floor in range(project.floors):
        label = "Ground" if floor == 0 else f"Level {floor}"
        frame = f"A{counter:02d}"; masonry = f"A{counter+1:02d}"; mep = f"A{counter+2:02d}"; finish = f"A{counter+3:02d}"
        raw.extend([
            (frame, f"3.{floor+1}", f"{label} RCC frame", 14, [previous_frame], 30, 3),
            (masonry, f"4.{floor+1}", f"{label} masonry", 10, [frame], 18, 1),
            (mep, f"5.{floor+1}", f"{label} MEP rough-in", 8, [masonry], 14, 1),
            (finish, f"6.{floor+1}", f"{label} plaster, flooring and paint", 15, [mep], 24, 1),
        ])
        previous_frame = frame
        floor_finishes.append(finish)
        counter += 4
    roof = f"A{counter:02d}"; facade = f"A{counter+1:02d}"; testing = f"A{counter+2:02d}"; handover = f"A{counter+3:02d}"
    raw.extend([
        (roof, "7.1", "Roof waterproofing and services", 9, [previous_frame], 16, 1),
        (facade, "7.2", "External facade and site works", 16, [roof, floor_finishes[-1]], 22, 2),
        (testing, "8.1", "Testing, commissioning and snagging", 8, floor_finishes + [facade], 12, 1),
        (handover, "8.2", "Documentation and handover", 3, [testing], 5, 0),
    ])
    total_weight = sum(duration * workers for _, _, _, duration, _, workers, _ in raw)
    activities = []
    for idx, (aid, wbs, name, duration, predecessors, workers, equipment) in enumerate(raw):
        cost = total_direct_cost * (duration * workers) / total_weight
        activities.append({
            "id": aid, "wbs": wbs, "description": name, "duration": duration,
            "predecessors": predecessors, "lag": 0, "labour": workers, "equipment": equipment,
            "direct_cost": round(cost, 2), "progress_pct": min(100, max(0, 82 - idx * 3)),
            "optimistic": max(1, round(duration * 0.8)), "most_likely": duration, "pessimistic": round(duration * 1.35),
        })
    return activities


def calculate_cpm(activities: list[dict], start_date=None) -> dict:
    by_id = {a["id"]: a.copy() for a in activities}
    successors = defaultdict(list)
    indegree = {aid: 0 for aid in by_id}
    for activity in by_id.values():
        for pred in activity.get("predecessors", []):
            if pred not in by_id:
                raise ValueError(f"Unknown predecessor {pred}")
            successors[pred].append(activity["id"])
            indegree[activity["id"]] += 1
    queue = deque(sorted(aid for aid, degree in indegree.items() if degree == 0))
    order = []
    while queue:
        node = queue.popleft(); order.append(node)
        for nxt in successors[node]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                queue.append(nxt)
    if len(order) != len(by_id):
        raise ValueError("Cyclic activity dependencies are not permitted")

    for aid in order:
        activity = by_id[aid]
        activity["es"] = max((by_id[p]["ef"] + activity.get("lag", 0) for p in activity.get("predecessors", [])), default=0)
        activity["ef"] = activity["es"] + activity["duration"]
    duration = max(a["ef"] for a in by_id.values())
    for aid in reversed(order):
        activity = by_id[aid]
        activity["lf"] = min((by_id[s]["ls"] - by_id[s].get("lag", 0) for s in successors[aid]), default=duration)
        activity["ls"] = activity["lf"] - activity["duration"]
        activity["total_float"] = activity["ls"] - activity["es"]
        activity["free_float"] = min((by_id[s]["es"] for s in successors[aid]), default=duration) - activity["ef"]
        activity["critical"] = activity["total_float"] == 0
        if start_date:
            activity["start_date"] = (start_date + timedelta(days=activity["es"])).isoformat()
            activity["finish_date"] = (start_date + timedelta(days=activity["ef"])).isoformat()
    critical = [aid for aid in order if by_id[aid]["critical"]]
    return {"activities": [by_id[aid] for aid in order], "project_duration_days": duration, "critical_path": critical, "critical_count": len(critical)}

