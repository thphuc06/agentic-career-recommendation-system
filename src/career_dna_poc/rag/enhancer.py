"""
RAGEnhancer - Integrates RAG into the deterministic scoring pipeline.

This module:
1. Takes deterministic occupation rankings
2. Enriches each with semantic retrieval context (using O*NET descriptions for better matching)
3. Generates Vietnamese narratives
4. Returns enhanced candidates with RAG fields populated

RAG is OPTIONAL - if it fails, candidates remain unchanged.
"""

import logging
from pathlib import Path
from typing import Any

from career_dna_poc.schemas import OccupationFitCandidate
from career_dna_poc.rag.retriever import SemanticRetriever
from career_dna_poc.rag.context_builder import ContextBuilder, OccupationContext
from career_dna_poc.rag.narrative_generator import NarrativeGenerator

logger = logging.getLogger(__name__)


class RAGEnhancer:
    """
    Enhances deterministic occupation recommendations with RAG context.

    Does NOT modify scores - only adds narrative and market context.
    Gracefully degrades if RAG is unavailable.
    """

    def __init__(
        self,
        retriever: SemanticRetriever | None = None,
        occupation_catalog: dict[str, dict] | None = None,
        interest_profiles: list[dict] | None = None,
        enabled: bool = True,
    ):
        """
        Initialize enhancer.

        Args:
            retriever: SemanticRetriever instance (if None, RAG is disabled)
            occupation_catalog: Dict mapping onet_soc_code → {title, description}
            interest_profiles: List of O*NET interest profile entries for O*NET fallback
            enabled: Whether RAG enhancement is enabled
        """
        self.retriever = retriever
        self.occupation_catalog = occupation_catalog or {}
        self.interest_profiles = interest_profiles or []
        self.enabled = enabled and retriever is not None
        self.narrative_generator = NarrativeGenerator() if self.enabled else None

        if self.enabled:
            logger.info(
                f"✅ RAG enhancement enabled "
                f"({len(self.occupation_catalog)} occs, "
                f"{len(self.interest_profiles)} interest profiles)"
            )
        else:
            logger.info("⚠️ RAG enhancement disabled (no retriever)")

    @classmethod
    def from_index_dir(
        cls,
        index_dir: str | Path,
        enabled: bool = True,
        use_gpu: bool = False,
    ) -> "RAGEnhancer":
        """
        Create enhancer from saved FAISS indexes.

        Args:
            index_dir: Directory containing FAISS indexes
            enabled: Whether to enable RAG
            use_gpu: Whether to use GPU for embedding

        Returns:
            RAGEnhancer instance
        """
        if not enabled:
            logger.info("RAG explicitly disabled")
            return cls(retriever=None, enabled=False)

        index_dir = Path(index_dir)
        if not index_dir.exists():
            logger.warning(f"Index directory not found: {index_dir}")
            logger.warning("RAG enhancement disabled")
            return cls(retriever=None, enabled=False)

        try:
            retriever = SemanticRetriever.load(index_dir, use_gpu=use_gpu)
            return cls(retriever=retriever, enabled=True)
        except Exception as e:
            logger.error(f"Failed to load RAG retriever: {e}")
            logger.warning("RAG enhancement disabled")
            return cls(retriever=None, enabled=False)

    def enhance_candidates(
        self,
        candidates: list[OccupationFitCandidate],
        user_profile: dict,
        top_k_jobs: int = 20,
        top_k_guidance: int = 5,
    ) -> list[OccupationFitCandidate]:
        """
        Enhance occupation candidates with RAG context.

        Args:
            candidates: Deterministic occupation rankings
            user_profile: User assessment profile (RIASEC, Big Five, EQ)
            top_k_jobs: Number of jobs to retrieve per occupation
            top_k_guidance: Number of Q&As to retrieve per occupation

        Returns:
            Enhanced candidates with RAG fields populated
        """
        if not self.enabled:
            logger.info("RAG enhancement skipped (disabled)")
            return candidates

        if not candidates:
            logger.warning("No candidates to enhance")
            return candidates

        logger.info(f"Enhancing {len(candidates)} occupation candidates with RAG")

        enhanced = []
        for candidate in candidates:
            try:
                enhanced_candidate = self._enhance_single(
                    candidate=candidate,
                    user_profile=user_profile,
                    top_k_jobs=top_k_jobs,
                    top_k_guidance=top_k_guidance,
                )
                enhanced.append(enhanced_candidate)
            except Exception as e:
                logger.error(f"Failed to enhance '{candidate.title}': {e}")
                # Keep candidate unchanged
                enhanced.append(candidate)

        logger.info(f"RAG enhancement complete: {len(enhanced)}/{len(candidates)} succeeded")
        return enhanced

    def _enhance_single(
        self,
        candidate: OccupationFitCandidate,
        user_profile: dict,
        top_k_jobs: int = 20,
        top_k_guidance: int = 5,
        qa_relevance_threshold: float = 0.6,
        min_similarity: float = 0.25,
    ) -> OccupationFitCandidate:
        """Enhance a single occupation candidate."""
        occupation_name = candidate.title
        onet_code = candidate.onet_soc_code

        # Get description from catalog
        description = None
        if onet_code in self.occupation_catalog:
            description = self.occupation_catalog[onet_code].get("description")

        # Retrieve market data with threshold filtering
        vietjobs_results = self.retriever.search_vietjobs(
            occupation_name, top_k=top_k_jobs, min_similarity=min_similarity
        )

        # Extract related occupations from VietJobs with O*NET fallback
        related_occupations = self.retriever._extract_related_occupations(
            vietjobs_results,
            occupation_name,
            occupation_catalog=self.occupation_catalog,
            interest_profiles=self.interest_profiles,
        )

        # Retrieve career guidance with relevance filtering
        guidance_query = f"career advice for {occupation_name}"
        all_guidance = self.retriever.search_guidance(
            guidance_query, top_k=top_k_guidance * 2  # Get more to filter
        )

        # Filter irrelevant Q&As
        guidance_results = [
            qa for qa in all_guidance
            if qa.get("similarity_score", 0) >= qa_relevance_threshold
        ][:top_k_guidance]

        # If no relevant Q&As, skip guidance section entirely
        has_guidance = len(guidance_results) > 0

        # Build context
        context = ContextBuilder.build(
            occupation_name=occupation_name,
            match_score=candidate.overall_score,
            user_profile=user_profile,
            vietjobs_results=vietjobs_results,
            guidance_results=guidance_results,
        )

        # Generate narrative
        narrative = self.narrative_generator.generate_for_occupation(context)

        # Extract skills from O*NET description (primary) + VietJobs (secondary)
        onet_skills = self._extract_skills_from_description(description) if description else []
        
        # VietJobs technical skills
        market_skills = context.market_context.get("top_technical_skills", [])
        market_skill_names = [skill for skill, count in market_skills[:8]]
        
        # VietJobs soft skills
        soft_skills = context.market_context.get("top_soft_skills", [])
        soft_skill_names = [skill for skill, count in soft_skills[:6]]

        # Combine O*NET + VietJobs technical skills (deduplicate case-insensitive)
        all_technical_skills = onet_skills.copy()
        all_technical_lower = [s.lower() for s in all_technical_skills]

        for skill in market_skill_names:
            skill_lower = skill.lower()
            # Skip if already in list (case-insensitive match)
            if skill_lower not in all_technical_lower and len(all_technical_skills) < 12:
                all_technical_skills.append(skill)
                all_technical_lower.append(skill_lower)

        # Build market context summary
        market_context = {
            "job_count": context.market_context.get("job_count", 0),
            "salary": context.market_context.get("salary", {}),
            "top_locations": context.market_context.get("top_locations", [])[:3],
        }

        # Build career guidance summary (only if relevant)
        career_guidance = []
        if has_guidance:
            for qa in guidance_results[:3]:
                career_guidance.append({
                    "question": qa.get("instruction", "")[:200],
                    "answer": qa.get("response", "")[:300],
                })

        # Update candidate with RAG fields
        enhanced = candidate.model_copy(
            update={
                "rag_narrative": narrative,
                "rag_market_context": market_context,
                "rag_onet_skills": onet_skills[:5] if onet_skills else None,  # O*NET standardized
                "rag_market_skills": market_skill_names[:8] if market_skill_names else None,  # VietJobs technical
                "rag_soft_skills": soft_skill_names[:6] if soft_skill_names else None,  # VietJobs soft skills
                "rag_career_guidance": career_guidance if career_guidance else None,
                "rag_related_occupations": related_occupations,
                "rag_enabled": True,
            }
        )

        logger.info(f"Enhanced '{occupation_name}': "
                    f"narrative={len(narrative)} chars, "
                    f"market_jobs={market_context['job_count']}, "
                    f"onet_skills={len(onet_skills)}, "
                    f"market_skills={len(market_skill_names)}, "
                    f"related_occ={len(related_occupations)}, "
                    f"guidance={'yes' if has_guidance else 'no (filtered)'}")

        return enhanced

    def _extract_skills_from_description(self, description: str) -> list[str]:
        """
        Extract key skills/terms from O*NET occupation description.

        This provides standardized O*NET-aligned skills.

        Args:
            description: O*NET occupation description text

        Returns:
            List of extracted skill/keyword strings
        """
        if not description:
            return []

        import re

        # Common technical skill patterns in O*NET descriptions
        skill_patterns = [
            r'\b(?:Programming|Software Development|Systems Analysis|Data Analysis|Machine Learning|Artificial Intelligence|Database Design|Network Administration|Web Development|Project Management|Quality Assurance|Technical Writing|Research|Mathematics|Statistics)\b',
            r'\b(?:Communication|Leadership|Teamwork|Problem Solving|Critical Thinking|Active Listening|Reading Comprehension|Writing|Speaking|Judgment and Decision Making|Time Management|Coordination|Social Perceptiveness)\b',
        ]

        skills = set()
        for pattern in skill_patterns:
            matches = re.findall(pattern, description, re.IGNORECASE)
            skills.update(matches)

        # Also extract capitalized technical terms
        tech_terms = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', description)
        for term in tech_terms:
            if len(term) > 3 and term.lower() not in ['research', 'design', 'develop', 'update', 'work', 'may']:
                skills.add(term)

        return sorted(list(skills))[:15]  # Limit to top 15
