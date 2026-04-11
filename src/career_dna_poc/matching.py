from __future__ import annotations

from math import sqrt

from .schemas import (
    BIG_FIVE_DIMENSIONS,
    EQ_DIMENSIONS,
    RIASEC_DIMENSIONS,
    DeterministicAssessmentSnapshot,
    MajorFitCandidate,
    MajorFitCandidateList,
    MajorTaxonomyEntry,
    MarketEvidenceSnapshot,
    MarketEvidenceEntry,
    OccupationCatalogFixture,
    OccupationFitCandidate,
    OccupationFitCandidateList,
    OccupationInterestProfileFixture,
    OccupationMarketEvidenceEntry,
    OccupationMarketEvidenceFixture,
    OccupationWorkFitFixture,
)


NEUTRAL_COMPONENT_SCORE = 0.5
SCORING_FORMULA_VERSION = "occupation-first-60-20-20-v1"
WORKFIT_BIG_FIVE_WEIGHT = 0.8
WORKFIT_EQ_WEIGHT = 0.2


def _vector_from_snapshot(snapshot: DeterministicAssessmentSnapshot, dimensions: tuple[str, ...]) -> dict[str, float]:
    score_index = {score.dimension: score.normalized_score for score in snapshot.scores}
    return {dimension: score_index.get(dimension, 0.0) for dimension in dimensions}


def _euclidean_similarity(lhs: dict[str, float], rhs: dict[str, float]) -> float:
    dimensions = sorted(set(lhs) | set(rhs))
    if not dimensions:
        return 0.0
    distance = sqrt(sum((lhs.get(key, 0.0) - rhs.get(key, 0.0)) ** 2 for key in dimensions))
    max_distance = sqrt(len(dimensions))
    return round(1 - (distance / max_distance if max_distance else 0), 4)


def _pearson_similarity(lhs: dict[str, float], rhs: dict[str, float]) -> float:
    dimensions = sorted(set(lhs) | set(rhs))
    if not dimensions:
        return 0.0

    lhs_values = [lhs.get(dimension, 0.0) for dimension in dimensions]
    rhs_values = [rhs.get(dimension, 0.0) for dimension in dimensions]
    lhs_mean = sum(lhs_values) / len(lhs_values)
    rhs_mean = sum(rhs_values) / len(rhs_values)

    lhs_deltas = [value - lhs_mean for value in lhs_values]
    rhs_deltas = [value - rhs_mean for value in rhs_values]
    numerator = sum(left * right for left, right in zip(lhs_deltas, rhs_deltas, strict=True))
    lhs_variance = sum(delta * delta for delta in lhs_deltas)
    rhs_variance = sum(delta * delta for delta in rhs_deltas)

    if lhs_variance == 0 and rhs_variance == 0:
        return 1.0 if lhs_values == rhs_values else NEUTRAL_COMPONENT_SCORE
    if lhs_variance == 0 or rhs_variance == 0:
        return NEUTRAL_COMPONENT_SCORE

    denominator = sqrt(lhs_variance * rhs_variance)
    if denominator == 0:
        return NEUTRAL_COMPONENT_SCORE
    correlation = numerator / denominator
    normalized = (max(min(correlation, 1.0), -1.0) + 1) / 2
    return round(normalized, 4)


def _build_market_fit(entry: OccupationMarketEvidenceEntry | None) -> float:
    if entry is None:
        return NEUTRAL_COMPONENT_SCORE
    return round((entry.demand_signal + entry.salary_signal + entry.freshness_score) / 3, 4)


def build_market_snapshot(entries: OccupationMarketEvidenceFixture) -> MarketEvidenceSnapshot:
    return MarketEvidenceSnapshot(
        market_snapshot_version=entries.market_snapshot_version,
        policy_version=entries.policy_version,
        entries=entries.entries,
    )


def rank_occupations(
    snapshot: DeterministicAssessmentSnapshot,
    catalog: OccupationCatalogFixture,
    interest_profiles: OccupationInterestProfileFixture,
    workfit_profiles: OccupationWorkFitFixture,
    market_evidence: OccupationMarketEvidenceFixture,
) -> OccupationFitCandidateList:
    interest_vector = _vector_from_snapshot(snapshot, RIASEC_DIMENSIONS)
    work_style_vector = _vector_from_snapshot(snapshot, BIG_FIVE_DIMENSIONS)
    eq_vector = _vector_from_snapshot(snapshot, EQ_DIMENSIONS)

    identity_index = {occupation.onet_soc_code: occupation for occupation in catalog.occupations}
    workfit_index = {entry.onet_soc_code: entry for entry in workfit_profiles.entries}
    market_index = {entry.onet_soc_code: entry for entry in market_evidence.entries}

    candidates = []
    for interest_entry in interest_profiles.entries:
        occupation = identity_index.get(interest_entry.onet_soc_code)
        if occupation is None:
            continue

        missing_data_flags: list[str] = []
        interest_fit = _pearson_similarity(interest_vector, interest_entry.interest_profile)

        workfit_entry = workfit_index.get(interest_entry.onet_soc_code)
        if workfit_entry is None:
            work_fit = NEUTRAL_COMPONENT_SCORE
            missing_data_flags.append("missing_work_fit_profile")
        else:
            big_five_fit = _euclidean_similarity(work_style_vector, workfit_entry.work_style_profile)
            eq_fit = _euclidean_similarity(eq_vector, workfit_entry.eq_profile)
            work_fit = round((big_five_fit * WORKFIT_BIG_FIVE_WEIGHT) + (eq_fit * WORKFIT_EQ_WEIGHT), 4)

        market_entry = market_index.get(interest_entry.onet_soc_code)
        if market_entry is None:
            missing_data_flags.append("missing_market_evidence")
        market_fit = _build_market_fit(market_entry)
        overall_score = round((interest_fit * 0.60) + (work_fit * 0.20) + (market_fit * 0.20), 4)

        rationale = [
            f"interest_fit={interest_fit}",
            f"work_fit={work_fit}",
            f"market_fit={market_fit}",
            f"similarity_metric={interest_profiles.similarity_metric}",
            f"workfit_artifact={workfit_profiles.derivation_artifact}",
        ]
        if market_entry is not None:
            rationale.append(f"market_provenance={market_entry.provenance}")

        candidates.append(
            OccupationFitCandidate(
                onet_soc_code=occupation.onet_soc_code,
                title=occupation.title,
                description=occupation.description,
                interest_fit=interest_fit,
                work_fit=work_fit,
                market_fit=market_fit,
                overall_score=overall_score,
                scoring_formula_version=SCORING_FORMULA_VERSION,
                interest_profile_version=interest_profiles.interest_profile_version,
                workfit_mapping_version=workfit_profiles.workfit_mapping_version,
                market_snapshot_version=market_evidence.market_snapshot_version,
                supporting_role_families=occupation.related_role_families,
                missing_data_flags=missing_data_flags,
                rationale=rationale,
            )
        )

    candidates.sort(key=lambda item: (-item.overall_score, -item.interest_fit, item.onet_soc_code))
    return OccupationFitCandidateList(candidates=candidates)


def rank_major_clusters(
    snapshot: DeterministicAssessmentSnapshot,
    taxonomy: list[MajorTaxonomyEntry],
    market_entries: list[MarketEvidenceEntry],
) -> MajorFitCandidateList:
    interest_vector = _vector_from_snapshot(snapshot, RIASEC_DIMENSIONS)
    work_style_vector = _vector_from_snapshot(snapshot, BIG_FIVE_DIMENSIONS)
    eq_vector = _vector_from_snapshot(snapshot, EQ_DIMENSIONS)

    market_index = {entry.major_id: entry for entry in market_entries}
    candidates = []
    for major in taxonomy:
        interest_fit = _euclidean_similarity(interest_vector, major.interest_profile)
        work_style_fit = round(
            (_euclidean_similarity(work_style_vector, major.work_style_profile) * 0.7)
            + (_euclidean_similarity(eq_vector, major.eq_profile) * 0.3),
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
