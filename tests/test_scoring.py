from career_dna_poc.fixtures import load_assessment_definitions
from career_dna_poc.schemas import AssessmentSubmission, RawResponse
from career_dna_poc.scoring import score_assessment


def test_scoring_is_deterministic() -> None:
    definitions = load_assessment_definitions()
    responses = [
        RawResponse(item_id="RIASEC_I_1", value=5),
        RawResponse(item_id="RIASEC_I_2", value=4),
        RawResponse(item_id="BIG5_C_1", value=5),
        RawResponse(item_id="BIG5_C_2", value=1),
        RawResponse(item_id="EQ_1", value=2),
    ]
    submission = AssessmentSubmission(user_id="u1", responses=responses)
    first = score_assessment(definitions, submission)
    second = score_assessment(definitions, submission)
    assert first.model_dump(exclude={"created_at"}) == second.model_dump(exclude={"created_at"})
    score_index = {score.dimension: score.normalized_score for score in first.scores}
    assert score_index["I"] > 0
    assert score_index["C_big5"] > 0
    assert first.assessment_versions["riasec"] == "2026.04-poc"
    assert first.scoring_versions["big_five"] == "det-v1"
