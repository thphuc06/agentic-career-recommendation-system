from career_dna_poc.arbitration import arbitrate_scoring, compute_scoring_diff
from career_dna_poc.schemas import (
    DeterministicAssessmentSnapshot,
    DimensionScore,
    ModelScoringSnapshot,
)


def test_arbitration_fallback_when_diff_is_large() -> None:
    snapshot = DeterministicAssessmentSnapshot(
        assessment_version="v1",
        item_bank_version="v1",
        scoring_version="s1",
        assessment_versions={"riasec": "v1"},
        scoring_versions={"riasec": "s1"},
        locale="vi-VN",
        scores=[
            DimensionScore(dimension="R", raw_score=5, normalized_score=0.9, answered_items=1, max_items=1),
            DimensionScore(dimension="I", raw_score=1, normalized_score=0.1, answered_items=1, max_items=1),
        ],
        completeness=1.0,
        top_signals=["R"],
    )
    model = ModelScoringSnapshot(
        model_name="demo-model",
        model_version="0.1",
        lineage="test",
        confidence_by_dimension={"R": 0.1, "I": 0.9},
        rationale_anchors=["fixture"],
        locale="vi-VN",
    )
    diff = compute_scoring_diff(snapshot, model, threshold=0.2)
    verdict = arbitrate_scoring(diff)
    assert diff.threshold_crossed is True
    assert verdict.mode == "model_suppressed"


def test_arbitration_defaults_to_deterministic_only_when_safe() -> None:
    snapshot = DeterministicAssessmentSnapshot(
        assessment_version="v1",
        item_bank_version="v1",
        scoring_version="s1",
        assessment_versions={"riasec": "v1"},
        scoring_versions={"riasec": "s1"},
        locale="vi-VN",
        scores=[DimensionScore(dimension="R", raw_score=4, normalized_score=0.7, answered_items=1, max_items=1)],
        completeness=1.0,
        top_signals=["R"],
    )
    model = ModelScoringSnapshot(
        model_name="demo-model",
        model_version="0.1",
        lineage="test",
        confidence_by_dimension={"R": 0.71},
        rationale_anchors=["fixture"],
        locale="vi-VN",
    )
    diff = compute_scoring_diff(snapshot, model, threshold=0.2)
    verdict = arbitrate_scoring(diff)
    assert diff.threshold_crossed is False
    assert verdict.mode == "deterministic_only"
