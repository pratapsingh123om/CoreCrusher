from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health():
    assert client.get("/health").json()["status"] == "ok"


def test_demo_is_calculated():
    response = client.get("/api/demo")
    assert response.status_code == 200
    data = response.json()
    assert data["boq"]["totals"]["grand_total"] > 0
    assert data["optimization"]["feasible"] is True
    assert data["optimization"]["solver"] in {"Google OR-Tools CP-SAT", "Deterministic serial schedule generation fallback"}


def test_nagar_ghat_case_study_is_reproducible_and_traceable():
    first = client.get("/api/case-studies/nagar-ghat")
    second = client.get("/api/case-studies/nagar-ghat")

    assert first.status_code == 200
    assert first.json() == second.json()
    case = first.json()
    assert case["case_id"] == "NG-CAG-v1"
    assert case["calculated"]["cost_increase_crore"] == 28.85
    assert case["calculated"]["cost_growth_pct"] == 163.2
    assert case["calculated"]["portfolio_delay_rate_pct"] == 87.5
    assert case["release_control"]["decision"] == "HOLD"
    assert case["consistency"]["executions"] == 3
    assert case["consistency"]["all_outputs_identical"] is True
    assert len(case["consistency"]["calculation_fingerprint"]) == 64

