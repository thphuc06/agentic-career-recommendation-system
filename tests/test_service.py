from pathlib import Path

from fastapi.testclient import TestClient

from career_dna_poc.service import app


client = TestClient(app)
FIXTURE_PATH = Path(__file__).resolve().parents[1] / "data" / "fixtures" / "sample_user_responses.json"


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_recommendation_flow() -> None:
    payload = FIXTURE_PATH.read_text(encoding="utf-8")
    response = client.post("/recommend", content=payload, headers={"Content-Type": "application/json"})
    body = response.json()
    assert response.status_code == 200
    assert body["qa_verdict"]["passed"] is True
    assert body["recommendation_draft"]["major_fit_candidate_list"]["artifact_type"] == "major_fit_candidate_list"
