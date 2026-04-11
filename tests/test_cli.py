from __future__ import annotations

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from career_dna_poc.cli import app


runner = CliRunner()
FIXTURE_PATH = Path(__file__).resolve().parents[1] / "data" / "fixtures" / "sample_user_responses.json"


def _recommendation_payload() -> dict[str, object]:
    result = runner.invoke(app, ["recommend", str(FIXTURE_PATH)])
    assert result.exit_code == 0
    return json.loads(result.stdout)


def test_score_cli_is_reproducible() -> None:
    first = runner.invoke(app, ["score", str(FIXTURE_PATH)])
    second = runner.invoke(app, ["score", str(FIXTURE_PATH)])
    assert first.exit_code == 0
    assert second.exit_code == 0
    first_payload = json.loads(first.stdout)
    second_payload = json.loads(second.stdout)
    first_payload.pop("created_at", None)
    second_payload.pop("created_at", None)
    assert first_payload == second_payload


def test_recommend_cli_reflects_occupation_first_output() -> None:
    payload = _recommendation_payload()
    candidate_list = payload["recommendation_draft"].get("occupation_fit_candidate_list")
    if candidate_list is None:
        pytest.xfail("Occupation-first CLI output has not landed in this branch yet.")
    assert payload["qa_verdict"]["passed"] is True
    assert candidate_list["artifact_type"] == "occupation_fit_candidate_list"
