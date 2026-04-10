from __future__ import annotations

from math import sqrt

from .schemas import (
    DeterministicAssessmentSnapshot,
    MajorFitCandidate,
    MajorFitCandidateList,
    MajorTaxonomyEntry,
    MarketEvidenceEntry,
    MarketEvidenceSnapshot,
)


def _vector_from_snapshot(snapshot: DeterministicAssessmentSnapshot, dimensions: list[str]) -> dict[str, float]:
    score_index = {score.dimension: score.normalized_score for score in snapshot.scores}
    return {dimension: score_index.get(dimension, 0.0) for dimension in dimensions}


def _similarity(lhs: dict[str, float], rhs: dict[str, float]) -> float:
    dimensions = sorted(set(lhs) | set(rhs))
    if not dimensions:
        return 0.0
    distance = sqrt(sum((lhs.get(key, 0.0) - rhs.get(key, 0.0)) ** 2 for key in dimensions))
    max_distance = sqrt(len(dimensions))
    return round(1 - (distance / max_distance if max_distance else 0), 4)


def build_market_snapshot(entries: list[MarketEvidenceEntry]) -> MarketEvidenceSnapshot:
    return MarketEvidenceSnapshot(entries=entries)


def rank_major_clusters(
    snapshot: DeterministicAssessmentSnapshot,
    taxonomy: list[MajorTaxonomyEntry],
    market_entries: list[MarketEvidenceEntry],
) -> MajorFitCandidateList:
    interest_vector = _vector_from_snapshot(snapshot, ["R", "I", "A", "S", "E", "C"])
    work_style_vector = _vector_from_snapshot(snapshot, ["O", "C_big5", "E_big5", "A_big5", "N"])
    eq_vector = _vector_from_snapshot(snapshot, ["self_awareness", "empathy", "regulation", "conflict_handling"])

    market_index = {entry.major_id: entry for entry in market_entries}
    candidates = []
    for major in taxonomy:
        interest_fit = _similarity(interest_vector, major.interest_profile)
        work_style_fit = round(
            (_similarity(work_style_vector, major.work_style_profile) * 0.7)
            + (_similarity(eq_vector, major.eq_profile) * 0.3),
            4,
        )
        evidence = market_index.get(major.major_id)
        market_fit = round(
            ((evidence.demand_signal + evidence.salary_signal + evidence.freshness_score) / 3) if evidence else 0.4,
            4,
        )
        overall_score = round((interest_fit * 0.45) + (work_style_fit * 0.35) + (market_fit * 0.20), 4)
        candidates.append(
            MajorFitCandidate(
                major_id=major.major_id,
                cluster_name=major.cluster_name,
                interest_fit=interest_fit,
                work_style_fit=work_style_fit,
                market_fit=market_fit,
                overall_score=overall_score,
                supporting_role_families=major.related_role_families,
                rationale=[
                    f"interest_fit={interest_fit}",
                    f"work_style_fit={work_style_fit}",
                    f"market_fit={market_fit}",
                ],
            )
        )
    candidates.sort(key=lambda item: item.overall_score, reverse=True)
    return MajorFitCandidateList(candidates=candidates)
