from __future__ import annotations

from .agents import build_supervisor
from .fixtures import load_assessment_definitions, load_major_taxonomy, load_market_evidence
from .matching import build_market_snapshot, rank_major_clusters
from .schemas import AssessmentSubmission, QAVerdict, RecommendationDraft
from .scoring import score_assessment


def run_pipeline(submission: AssessmentSubmission) -> tuple[RecommendationDraft, QAVerdict]:
    definitions = load_assessment_definitions()
    taxonomy = load_major_taxonomy()
    evidence_entries = load_market_evidence()

    snapshot = score_assessment(definitions, submission)
    major_list = rank_major_clusters(snapshot, taxonomy, evidence_entries)
    market_snapshot = build_market_snapshot(evidence_entries)

    draft = RecommendationDraft(
        user_id=submission.user_id,
        deterministic_snapshot=snapshot,
        major_fit_candidate_list=major_list,
        market_evidence_snapshot=market_snapshot,
        narrative="",
        roadmap=[],
        assumptions=[
            "This scaffold uses fixture major taxonomy and fixture market evidence.",
            "Deterministic scoring is the active truth path for v1.",
        ],
        confidence_notes=[
            f"Assessment completeness={snapshot.completeness}",
            "Recommendation quality depends on taxonomy quality and localized evidence.",
        ],
    )
    supervisor = build_supervisor()
    return supervisor.finalize(draft)
