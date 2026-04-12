from __future__ import annotations

from fastapi.testclient import TestClient

from career_dna_poc.fixtures import load_assessment_definitions
from career_dna_poc.service import app


client = TestClient(app)


def _build_complete_form() -> dict[str, str]:
    form_data = {"user_id": "ui-test-user", "locale": "vi-VN"}
    definitions = load_assessment_definitions()

    for assessment in definitions.values():
        for item in assessment.items:
            form_data[f"answer_{item.id}"] = "4"

    return form_data


def test_assessment_page_renders() -> None:
    response = client.get("/assessment?mode=demo")
    assert response.status_code == 200
    assert "assessment-form" in response.text
    assert "Career DNA Vietnam" in response.text


def test_submit_returns_results_page() -> None:
    response = client.post("/submit", data=_build_complete_form())
    assert response.status_code == 200
    assert "Top 10" in response.text
    assert "candidate-card" in response.text
    assert "Assessment Results" in response.text
