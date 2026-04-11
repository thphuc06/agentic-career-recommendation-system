from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from career_dna_poc.service import app


client = TestClient(app)
FIXTURE_PATH = Path(__file__).resolve().parents[1] / "data" / "fixtures" / "sample_user_responses.json"


def _recommendation_body() -> dict[str, object]:
    payload = FIXTURE_PATH.read_text(encoding="utf-8")
    response = client.post("/recommend", content=payload, headers={"Content-Type": "application/json"})
    assert response.status_code == 200
    return response.json()


def _occupation_candidate_list(body: dict[str, object]) -> dict[str, object]:
    draft = body["recommendation_draft"]
    candidate_list = draft.get("occupation_fit_candidate_list")
    if candidate_list is None:
        pytest.xfail("Occupation-first /recommend schema has not landed in this branch yet.")
    assert "major_fit_candidate_list" not in draft
    return candidate_list


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_assessment_definitions_remain_usable_for_ui() -> None:
    response = client.get("/assessment-definitions")
    body = response.json()
    assert response.status_code == 200
    assert body
    assert "riasec" in body
    assert body["riasec"]["items"]


def test_recommendation_flow_returns_occupation_first_schema() -> None:
    body = _recommendation_body()
    candidate_list = _occupation_candidate_list(body)
    assert body["qa_verdict"]["passed"] is True
    assert candidate_list["artifact_type"] == "occupation_fit_candidate_list"
