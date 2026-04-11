from pathlib import Path

import pytest

from career_dna_poc.pipeline import run_pipeline
from career_dna_poc.schemas import AssessmentSubmission


FIXTURE_PATH = Path(__file__).resolve().parents[1] / "data" / "fixtures" / "sample_user_responses.json"


def _load_submission() -> AssessmentSubmission:
    return AssessmentSubmission.model_validate_json(FIXTURE_PATH.read_text(encoding="utf-8"))


def _occupation_candidates() -> list[dict[str, object]]:
    draft, _ = run_pipeline(_load_submission())
    payload = draft.model_dump(mode="json")
    candidate_list = payload.get("occupation_fit_candidate_list")
    if candidate_list is None:
        pytest.xfail("Occupation-first ranking contract has not landed in this branch yet.")
    assert "major_fit_candidate_list" not in payload
    return candidate_list["candidates"]


def test_occupation_fit_is_ranked_deterministically() -> None:
    first = _occupation_candidates()
    second = _occupation_candidates()
    assert len(first) >= 3
    assert first == second
    assert first[0]["overall_score"] >= first[1]["overall_score"]


def test_occupation_candidate_exposes_traceability_fields() -> None:
    top_candidate = _occupation_candidates()[0]
    expected_fields = {
        "onet_soc_code",
        "title",
        "interest_fit",
        "work_fit",
        "market_fit",
        "overall_score",
        "scoring_formula_version",
        "interest_profile_version",
        "workfit_mapping_version",
        "market_snapshot_version",
    }
    assert expected_fields.issubset(top_candidate)
    assert "description" in top_candidate or "summary" in top_candidate


def test_occupation_overall_score_uses_60_20_20_weighting() -> None:
    top_candidate = _occupation_candidates()[0]
    expected_score = round(
        (top_candidate["interest_fit"] * 0.60)
        + (top_candidate["work_fit"] * 0.20)
        + (top_candidate["market_fit"] * 0.20),
        4,
    )
    assert top_candidate["overall_score"] == pytest.approx(expected_score, abs=1e-4)
