from __future__ import annotations

from collections import defaultdict

from .schemas import AssessmentDefinition, AssessmentSubmission, DeterministicAssessmentSnapshot, DimensionScore


def _normalize(value: float, min_value: float, max_value: float) -> float:
    if max_value == min_value:
        return 0.0
    return round((value - min_value) / (max_value - min_value), 4)


def score_assessment(
    definitions: dict[str, AssessmentDefinition],
    submission: AssessmentSubmission,
) -> DeterministicAssessmentSnapshot:
    dimension_totals: dict[str, float] = defaultdict(float)
    answered_counts: dict[str, int] = defaultdict(int)
    max_counts: dict[str, int] = defaultdict(int)

    item_index = {}
    version = None
    scoring_version = None
    assessment_versions: dict[str, str] = {}
    scoring_versions: dict[str, str] = {}
    for definition in definitions.values():
        version = version or definition.version
        scoring_version = scoring_version or definition.scoring_version
        assessment_versions[definition.assessment_id] = definition.version
        scoring_versions[definition.assessment_id] = definition.scoring_version
        for item in definition.items:
            item_index[item.id] = item
            max_counts[item.dimension] += 1

    for response in submission.responses:
        item = item_index.get(response.item_id)
        if item is None:
            continue
        if item.rubric_map:
            score = float(item.rubric_map.get(str(response.value), 0.0))
        else:
            raw = int(response.value)
            if item.reverse_scored:
                raw = item.scale_max + item.scale_min - raw
            score = float(raw)
        dimension_totals[item.dimension] += score
        answered_counts[item.dimension] += 1

    scores = []
    for dimension in sorted(max_counts):
        answered = answered_counts.get(dimension, 0)
        item_count = max_counts[dimension]
        if answered:
            if dimension in {"self_awareness", "empathy", "regulation", "conflict_handling"}:
                normalized = _normalize(dimension_totals[dimension], 0, item_count)
            else:
                normalized = _normalize(dimension_totals[dimension], answered * 1, answered * 5)
        else:
            normalized = 0.0
        scores.append(
            DimensionScore(
                dimension=dimension,
                raw_score=round(dimension_totals[dimension], 4),
                normalized_score=normalized,
                answered_items=answered,
                max_items=item_count,
            )
        )

    completeness = round(sum(answered_counts.values()) / max(sum(max_counts.values()), 1), 4)
    top_signals = [item.dimension for item in sorted(scores, key=lambda score: score.normalized_score, reverse=True)[:4]]

    return DeterministicAssessmentSnapshot(
        assessment_version=version or "unknown",
        item_bank_version=version or "unknown",
        scoring_version=scoring_version or "unknown",
        assessment_versions=assessment_versions,
        scoring_versions=scoring_versions,
        locale=submission.locale,
        scores=scores,
        completeness=completeness,
        top_signals=top_signals,
    )
