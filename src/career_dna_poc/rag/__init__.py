"""RAG module for semantic retrieval and narrative generation."""

from career_dna_poc.rag.embedder import NeuralEmbedder, TFIDFEmbedder
from career_dna_poc.rag.retriever import SemanticRetriever
from career_dna_poc.rag.aggregator import VietJobsAggregator
from career_dna_poc.rag.context_builder import ContextBuilder, OccupationContext
from career_dna_poc.rag.narrative_generator import NarrativeGenerator
from career_dna_poc.rag.templates_vi import generate_full_narrative

__all__ = [
    "NeuralEmbedder",
    "TFIDFEmbedder",
    "SemanticRetriever",
    "VietJobsAggregator",
    "ContextBuilder",
    "OccupationContext",
    "NarrativeGenerator",
    "generate_full_narrative",
]
