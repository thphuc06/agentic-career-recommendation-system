"""
ContextBuilder - Build structured occupation context for narrative generation.

Combines:
- User profile (RIASEC, Big Five, EQ scores)
- Occupation match data (similarity scores)
- Market context (from VietJobs aggregation)
- Career guidance (from Q&A retrieval)

Into a single context object ready for narrative generation.
"""

import logging

from career_dna_poc.rag.aggregator import VietJobsAggregator

logger = logging.getLogger(__name__)


class OccupationContext:
    """
    Holds all context for a single occupation recommendation.
    """

    def __init__(
        self,
        occupation_name: str,
        match_score: float,
        user_profile: dict,
        market_context: dict,
        career_guidance: list[dict],
    ):
        """
        Initialize occupation context.

        Args:
            occupation_name: O*NET occupation name
            match_score: Deterministic match score (0-1)
            user_profile: User's assessment scores
            market_context: Aggregated market data from VietJobsAggregator
            career_guidance: List of relevant Q&A pairs
        """
        self.occupation_name = occupation_name
        self.match_score = match_score
        self.user_profile = user_profile
        self.market_context = market_context
        self.career_guidance = career_guidance

    def to_dict(self) -> dict:
        """Convert to dict for serialization."""
        return {
            "occupation": self.occupation_name,
            "match_score": round(self.match_score, 3),
            "user_profile_summary": self._summarize_user_profile(),
            "market_context": self.market_context,
            "career_guidance": self._summarize_career_guidance(),
        }

    def _summarize_user_profile(self) -> dict:
        """Create summary of user profile relevant to this occupation."""
        return {
            "riasec": self.user_profile.get("riasec", {}),
            "big_five": self.user_profile.get("big_five", {}),
            "eq_score": self.user_profile.get("eq_score", 0),
        }

    def _summarize_career_guidance(self) -> list[dict]:
        """Summarize career guidance Q&As."""
        summaries = []
        for qa in self.career_guidance[:3]:  # Top 3
            summaries.append({
                "question": qa.get("instruction", "")[:200],
                "answer": qa.get("response", "")[:300],
                "relevance": round(qa.get("similarity_score", 0), 3),
            })
        return summaries


class ContextBuilder:
    """
    Builds OccupationContext objects from retrieval results.
    """

    @staticmethod
    def build(
        occupation_name: str,
        match_score: float,
        user_profile: dict,
        vietjobs_results: list[dict],
        guidance_results: list[dict],
    ) -> OccupationContext:
        """
        Build occupation context from raw retrieval results.

        Args:
            occupation_name: Occupation name
            match_score: Deterministic match score
            user_profile: User assessment profile
            vietjobs_results: Raw VietJobs search results
            guidance_results: Raw Career Guidance search results

        Returns:
            OccupationContext ready for narrative generation
        """
        # Aggregate market data
        aggregator = VietJobsAggregator(vietjobs_results)
        market_context = aggregator.aggregate()

        # Build context object
        context = OccupationContext(
            occupation_name=occupation_name,
            match_score=match_score,
            user_profile=user_profile,
            market_context=market_context,
            career_guidance=guidance_results,
        )

        logger.info(f"Built context for '{occupation_name}': "
                    f"market_jobs={market_context['job_count']}, "
                    f"guidance_qas={len(guidance_results)}")

        return context

    @staticmethod
    def build_for_top_occupations(
        occupations: list[dict],
        user_profile: dict,
        retriever,
        occupation_catalog: dict | None = None,
        top_k_jobs_per_occupation: int = 20,
        top_k_guidance_per_occupation: int = 5,
    ) -> list[OccupationContext]:
        """
        Build contexts for multiple occupations.

        Args:
            occupations: List of dicts with 'occupation_name' and 'match_score'
            user_profile: User assessment profile
            retriever: SemanticRetriever instance
            occupation_catalog: Dict mapping onet_soc_code → {title, description}
            top_k_jobs_per_occupation: Number of jobs to retrieve per occupation
            top_k_guidance_per_occupation: Number of Q&As to retrieve per occupation

        Returns:
            List of OccupationContext objects
        """
        contexts = []

        for occ in occupations:
            occupation_name = occ["occupation_name"]
            match_score = occ["match_score"]
            onet_code = occ.get("onet_soc_code", "")

            # Get description from catalog if available
            description = None
            if occupation_catalog and onet_code:
                occ_data = occupation_catalog.get(onet_code, {})
                description = occ_data.get("description")

            # Retrieve market data (with description for better matching)
            vietjobs_results = retriever.search_vietjobs(
                occupation_name, top_k=top_k_jobs_per_occupation, description=description
            )

            # Retrieve career guidance
            guidance_query = f"career advice for {occupation_name}"
            guidance_results = retriever.search_guidance(
                guidance_query, top_k=top_k_guidance_per_occupation
            )

            # Build context
            context = ContextBuilder.build(
                occupation_name=occupation_name,
                match_score=match_score,
                user_profile=user_profile,
                vietjobs_results=vietjobs_results,
                guidance_results=guidance_results,
            )

            contexts.append(context)

        logger.info(f"Built {len(contexts)} occupation contexts")
        return contexts
