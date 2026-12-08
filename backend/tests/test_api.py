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

