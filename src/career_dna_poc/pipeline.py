from __future__ import annotations

from .agents import build_supervisor
from .fixtures import (
    load_assessment_definitions,
    load_occupation_market_evidence,
    load_occupation_catalog,
    load_occupation_interest_profiles,
    load_occupation_workfit_profiles,
)
from .matching import build_market_snapshot, rank_occupations
from .schemas import AssessmentSubmission, QAVerdict, RecommendationDraft
from .scoring import score_assessment


def run_pipeline(submission: AssessmentSubmission) -> tuple[RecommendationDraft, QAVerdict]:
    definitions = load_assessment_definitions()
    occupation_catalog = load_occupation_catalog()
    interest_profiles = load_occupation_interest_profiles()
    workfit_profiles = load_occupation_workfit_profiles()
    evidence_entries = load_occupation_market_evidence()

    snapshot = score_assessment(definitions, submission)
    occupation_list = rank_occupations(
        snapshot=snapshot,
        catalog=occupation_catalog,
        interest_profiles=interest_profiles,
        workfit_profiles=workfit_profiles,
        market_evidence=evidence_entries,
    )
    market_snapshot = build_market_snapshot(evidence_entries)

    draft = RecommendationDraft(
        user_id=submission.user_id,
        deterministic_snapshot=snapshot,
        occupation_fit_candidate_list=occupation_list,
        market_evidence_snapshot=market_snapshot,
        narrative="",
        roadmap=[],
        assumptions=[
            "This scaffold uses local O*NET occupation fixtures and fixture Vietnam market evidence.",
            "Deterministic scoring is the active truth path for v1.",
            "Missing work-fit or market evidence falls back to neutral component defaults and is flagged in metadata.",
        ],
        confidence_notes=[
            f"Assessment completeness={snapshot.completeness}",
            "Recommendation quality depends on occupation profile quality and localized evidence freshness.",
        ],
    )
    supervisor = build_supervisor()
    return supervisor.finalize(draft)
