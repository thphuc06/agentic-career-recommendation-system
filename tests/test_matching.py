from pathlib import Path

from career_dna_poc.fixtures import load_assessment_definitions, load_major_taxonomy, load_market_evidence
from career_dna_poc.matching import rank_major_clusters
from career_dna_poc.schemas import AssessmentSubmission
from career_dna_poc.scoring import score_assessment


FIXTURE_PATH = Path(__file__).resolve().parents[1] / "data" / "fixtures" / "sample_user_responses.json"


def test_major_fit_is_ranked() -> None:
    definitions = load_assessment_definitions()
    payload = FIXTURE_PATH.read_text(encoding="utf-8")
    submission = AssessmentSubmission.model_validate_json(payload)
    snapshot = score_assessment(definitions, submission)
    candidates = rank_major_clusters(snapshot, load_major_taxonomy(), load_market_evidence())
    assert len(candidates.candidates) >= 3
    assert candidates.candidates[0].overall_score >= candidates.candidates[1].overall_score
