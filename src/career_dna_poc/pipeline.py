from __future__ import annotations

from pathlib import Path
import logging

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

logger = logging.getLogger(__name__)


def run_pipeline(
    submission: AssessmentSubmission,
    rag_enabled: bool = True,
    rag_index_dir: str | Path | None = None,
    rag_use_gpu: bool = False,
) -> tuple[RecommendationDraft, QAVerdict]:
    """
    Run the full Career DNA pipeline.

    Args:
        submission: User assessment submission
        rag_enabled: Whether to enable RAG enhancement
        rag_index_dir: Path to FAISS indexes (default: data/generated/)
        rag_use_gpu: Whether to use GPU for RAG embedding

    Returns:
        Finalized recommendation draft + QA verdict
    """
    definitions = load_assessment_definitions()
    occupation_catalog = load_occupation_catalog()
    interest_profiles = load_occupation_interest_profiles()
    workfit_profiles = load_occupation_workfit_profiles()
    evidence_entries = load_occupation_market_evidence()

    # Step 1: Deterministic scoring
    snapshot = score_assessment(definitions, submission)

    # Step 2: Rank occupations
    occupation_list = rank_occupations(
        snapshot=snapshot,
        catalog=occupation_catalog,
        interest_profiles=interest_profiles,
        workfit_profiles=workfit_profiles,
        market_evidence=evidence_entries,
    )

    market_snapshot = build_market_snapshot(evidence_entries)

    # Step 3: RAG enhancement (optional)
    if rag_enabled and occupation_list.candidates:
        try:
            # Default index directory
            if rag_index_dir is None:
                rag_index_dir = Path(__file__).resolve().parents[2] / "data" / "generated"

            from career_dna_poc.rag.enhancer import RAGEnhancer

            enhancer = RAGEnhancer.from_index_dir(
                index_dir=rag_index_dir,
                enabled=rag_enabled,
                use_gpu=rag_use_gpu,
            )

            # Load occupation catalog for descriptions
            try:
                occ_catalog = {
                    occ.onet_soc_code: {
                        "title": occ.title,
                        "description": occ.description,
                    }
                    for occ in occupation_catalog.occupations
                }
                enhancer.occupation_catalog = occ_catalog
                logger.info(f"Loaded {len(occ_catalog)} occupation descriptions for RAG")
            except Exception as e:
                logger.warning(f"Could not load occupation catalog: {e}")

            # Load interest profiles for O*NET fallback
            try:
                interest_profiles_fixture = load_occupation_interest_profiles()
                interest_profiles = [
                    {
                        "onet_soc_code": entry.onet_soc_code,
                        "interest_profile": entry.interest_profile,
                    }
                    for entry in interest_profiles_fixture.entries
                ]
                enhancer.interest_profiles = interest_profiles
                logger.info(f"Loaded {len(interest_profiles)} interest profiles for O*NET fallback")
            except Exception as e:
                logger.warning(f"Could not load interest profiles: {e}")

            # Build user profile from snapshot
            user_profile = _extract_user_profile(snapshot)

            # Enhance candidates
            enhanced_candidates = enhancer.enhance_candidates(
                candidates=occupation_list.candidates,
                user_profile=user_profile,
            )

            # Update occupation_list with enhanced candidates
            occupation_list = occupation_list.model_copy(
                update={"candidates": enhanced_candidates}
            )

            logger.info(f"RAG enhancement complete: {len(enhanced_candidates)} candidates enhanced")
        except Exception as e:
            logger.error(f"RAG enhancement failed: {e}")
            logger.warning("Continuing without RAG enhancement")

    # Step 4: Build recommendation draft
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
            "RAG enhancement adds Vietnamese narratives and market context without modifying scores.",
        ],
        confidence_notes=[
            f"Assessment completeness={snapshot.completeness}",
            "Recommendation quality depends on occupation profile quality and localized evidence freshness.",
        ],
    )
    supervisor = build_supervisor()
    return supervisor.finalize(draft)


def _extract_user_profile(snapshot) -> dict:
    """
    Extract user profile from deterministic snapshot for RAG.

    Returns:
        Dict with riasec, big_five, and eq_score
    """
    riasec = {}
    big_five = {}
    eq_scores = []

    for score in snapshot.scores:
        dim = score.dimension
        normalized = score.normalized_score

        # RIASEC dimensions: R, I, A, S, E, C
        if dim in ("R", "I", "A", "S", "E", "C"):
            riasec[dim] = normalized
        # Big Five dimensions: O, C_big5, E_big5, A_big5, N
        elif dim in ("O", "C_big5", "E_big5", "A_big5", "N"):
            big_five[dim] = normalized
        # EQ dimensions
        elif dim in ("self_awareness", "empathy", "regulation", "conflict_handling"):
            eq_scores.append(normalized)

    # Average EQ score across dimensions
    eq_score = sum(eq_scores) / len(eq_scores) if eq_scores else 0

    return {
        "riasec": riasec,
        "big_five": big_five,
        "eq_score": round(eq_score * 100, 1),
    }
