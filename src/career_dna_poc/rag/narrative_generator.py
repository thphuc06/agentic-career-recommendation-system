"""
NarrativeGenerator - Generate Vietnamese narratives for occupations.

Uses template-based approach (no LLM costs, fully deterministic, auditable).
"""

import logging

from career_dna_poc.rag.context_builder import OccupationContext
from career_dna_poc.rag.templates_vi import generate_full_narrative

logger = logging.getLogger(__name__)


class NarrativeGenerator:
    """
    Generates Vietnamese language narratives for occupation recommendations.

    Template-based approach ensures:
    - Deterministic output (same input → same narrative)
    - No LLM costs
    - Fully auditable
    - Vietnam-first language
    """

    def generate_for_occupation(self, context: OccupationContext) -> str:
        """
        Generate narrative for a single occupation.

        Args:
            context: OccupationContext object

        Returns:
            Vietnamese narrative string
        """
        context_dict = context.to_dict()
        narrative = generate_full_narrative(context_dict)

        logger.info(f"Generated narrative for '{context.occupation_name}': "
                    f"{len(narrative)} characters")

        return narrative

    def generate_for_all(
        self, contexts: list[OccupationContext]
    ) -> dict[str, str]:
        """
        Generate narratives for multiple occupations.

        Args:
            contexts: List of OccupationContext objects

        Returns:
            Dict mapping occupation_name → narrative
        """
        narratives = {}
        for context in contexts:
            narrative = self.generate_for_occupation(context)
            narratives[context.occupation_name] = narrative

        logger.info(f"Generated {len(narratives)} narratives")
        return narratives
