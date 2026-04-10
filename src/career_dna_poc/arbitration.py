from __future__ import annotations

from .schemas import (
    DeterministicAssessmentSnapshot,
    ModelScoringSnapshot,
    ScoringArbitrationVerdict,
    ScoringDiff,
)


def compute_scoring_diff(
    deterministic_snapshot: DeterministicAssessmentSnapshot,
    model_snapshot: ModelScoringSnapshot,
    threshold: float = 0.2,
) -> ScoringDiff:
    deterministic_scores = {score.dimension: score.normalized_score for score in deterministic_snapshot.scores}
    deltas = {}
    for dimension, confidence in model_snapshot.confidence_by_dimension.items():
        deltas[dimension] = round(abs(deterministic_scores.get(dimension, 0.0) - confidence), 4)
    aggregate = round(sum(deltas.values()) / max(len(deltas), 1), 4)
    return ScoringDiff(
        deltas=deltas,
        aggregate_disagreement=aggregate,
        threshold_crossed=aggregate > threshold,
    )


def arbitrate_scoring(scoring_diff: ScoringDiff) -> ScoringArbitrationVerdict:
    if scoring_diff.threshold_crossed:
        return ScoringArbitrationVerdict(
            mode="model_suppressed",
            fallback_reason="aggregate disagreement exceeded threshold",
            visible_model_output=False,
        )
    return ScoringArbitrationVerdict(
        mode="deterministic_only",
        fallback_reason="model output remains observational until explicitly promoted",
        visible_model_output=False,
    )
