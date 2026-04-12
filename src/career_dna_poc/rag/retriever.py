"""
SemanticRetriever - High-level interface for semantic search.

Loads FAISS indexes and provides search methods for:
- VietJobs (job postings)
- Career Guidance (Q&A pairs)
"""

import json
import logging
from pathlib import Path

import numpy as np

from career_dna_poc.rag.embedder import NeuralEmbedder, TFIDFEmbedder

logger = logging.getLogger(__name__)


class SemanticRetriever:
    """
    Loads and manages FAISS indexes for semantic retrieval.

    Provides search methods for VietJobs and Career Guidance datasets.
    """

    def __init__(
        self,
        embedder: NeuralEmbedder | TFIDFEmbedder,
        vietjobs_index,
        vietjobs_metadata: list[dict],
        guidance_index,
        guidance_metadata: list[dict],
    ):
        """
        Initialize retriever.

        Args:
            embedder: NeuralEmbedder or TFIDFEmbedder instance
            vietjobs_index: FAISS index for VietJobs
            vietjobs_metadata: List of metadata dicts for VietJobs
            guidance_index: FAISS index for Career Guidance
            guidance_metadata: List of metadata dicts for Career Guidance
        """
        self.embedder = embedder
        self.vietjobs_index = vietjobs_index
        self.vietjobs_metadata = vietjobs_metadata
        self.guidance_index = guidance_index
        self.guidance_metadata = guidance_metadata

        logger.info(f"SemanticRetriever initialized:")
        logger.info(f"  VietJobs: {len(vietjobs_metadata)} jobs indexed")
        logger.info(f"  Career Guidance: {len(guidance_metadata)} Q&As indexed")

    @classmethod
    def load(cls, index_dir: str | Path, use_gpu: bool = False):
        """
        Load retriever from saved indexes.

        Args:
            index_dir: Directory containing FAISS indexes and metadata
            use_gpu: Whether to use GPU for embedding (default: auto-detect)

        Returns:
            SemanticRetriever instance
        """
        index_dir = Path(index_dir)

        # Detect embedder type
        neural_config = index_dir / "vietjobs_model_config.json"
        tfidf_config = index_dir / "tfidf_vectorizer.json"

        if neural_config.exists():
            logger.info("Loading neural embedder...")
            device = "cuda" if use_gpu else None  # None = auto-detect
            embedder = NeuralEmbedder(device=device)
        elif tfidf_config.exists():
            logger.info("Loading TF-IDF embedder...")
            embedder = TFIDFEmbedder()
            embedder.load_vectorizer(tfidf_config)
        else:
            raise FileNotFoundError(
                f"No embedder config found in {index_dir}. "
                "Run build_rag_indexes.py first."
            )

        # Load VietJobs index
        vietjobs_index_path = index_dir / "vietjobs_index.faiss"
        if not vietjobs_index_path.exists():
            raise FileNotFoundError(f"VietJobs index not found: {vietjobs_index_path}")
        vietjobs_index = embedder.load_faiss_index(vietjobs_index_path)

        # Load VietJobs metadata
        vietjobs_meta_path = index_dir / "vietjobs_metadata.json"
        if not vietjobs_meta_path.exists():
            raise FileNotFoundError(f"VietJobs metadata not found: {vietjobs_meta_path}")
        with open(vietjobs_meta_path, "r", encoding="utf-8") as f:
            vietjobs_metadata = json.load(f)

        # Load Career Guidance index
        guidance_index_path = index_dir / "career_guidance_index.faiss"
        if not guidance_index_path.exists():
            raise FileNotFoundError(f"Career Guidance index not found: {guidance_index_path}")
        guidance_index = embedder.load_faiss_index(guidance_index_path)

        # Load Career Guidance metadata
        guidance_meta_path = index_dir / "career_guidance_metadata.json"
        if not guidance_meta_path.exists():
            raise FileNotFoundError(f"Career Guidance metadata not found: {guidance_meta_path}")
        with open(guidance_meta_path, "r", encoding="utf-8") as f:
            guidance_metadata = json.load(f)

        logger.info("✅ SemanticRetriever loaded successfully")
        return cls(embedder, vietjobs_index, vietjobs_metadata, guidance_index, guidance_metadata)

    def search_vietjobs(self, query: str, top_k: int = 10, min_similarity: float = 0.25) -> list[dict]:
        """
        Search VietJobs for matching job postings.

        Args:
            query: Occupation name or search query (e.g., "Software Developer")
            top_k: Number of results to return
            min_similarity: Minimum similarity threshold (default: 0.25)

        Returns:
            List of dicts with job metadata + similarity score
        """
        # Encode query
        query_embedding = self.embedder.encode_query(query)

        # Search FAISS index (get more for threshold filtering)
        scores, indices = self.embedder.search_index(
            self.vietjobs_index, query_embedding, top_k=top_k * 3
        )

        # Build results and apply threshold
        results = []
        for score, idx in zip(scores, indices):
            if score < min_similarity:
                continue  # Filter below threshold
            if 0 <= idx < len(self.vietjobs_metadata):
                result = self.vietjobs_metadata[idx].copy()
                result["similarity_score"] = float(score)
                results.append(result)

        # Return top_k after filtering
        final_results = results[:top_k]

        logger.info(f"VietJobs search for '{query}': found {len(final_results)} results "
                    f"(threshold={min_similarity}, filtered from {len(results)})")
        return final_results

    def search_guidance(self, query: str, top_k: int = 5) -> list[dict]:
        """
        Search Career Guidance Q&A dataset.

        Args:
            query: Question or topic (e.g., "skills for software developer")
            top_k: Number of Q&A pairs to return

        Returns:
            List of dicts with Q&A + similarity score
        """
        # Encode query
        query_embedding = self.embedder.encode_query(query)

        # Search FAISS index
        scores, indices = self.embedder.search_index(
            self.guidance_index, query_embedding, top_k
        )

        # Build results
        results = []
        for score, idx in zip(scores, indices):
            if 0 <= idx < len(self.guidance_metadata):
                result = self.guidance_metadata[idx].copy()
                result["similarity_score"] = float(score)
                results.append(result)

        logger.info(f"Career Guidance search for '{query}': found {len(results)} results")
        return results

    def search_occupation_context(
        self,
        occupation_name: str,
        top_k_jobs: int = 20,
        top_k_guidance: int = 5,
        min_similarity: float = 0.25,
    ) -> dict:
        """
        Get comprehensive context for an occupation.

        Args:
            occupation_name: Occupation name (e.g., "Software Developer")
            top_k_jobs: Number of matching jobs to retrieve
            top_k_guidance: Number of Q&A pairs to retrieve
            min_similarity: Minimum similarity threshold for VietJobs

        Returns:
            Dict with structured occupation context including related occupations
        """
        # Search VietJobs
        jobs = self.search_vietjobs(occupation_name, top_k=top_k_jobs, min_similarity=min_similarity)

        # Extract related occupations from job titles
        related_occupations = self._extract_related_occupations(jobs, occupation_name)

        # Search Career Guidance (append "career advice" to query)
        guidance_query = f"career advice for {occupation_name}"
        guidance = self.search_guidance(guidance_query, top_k=top_k_guidance)

        return {
            "occupation": occupation_name,
            "market_data": jobs,
            "career_guidance": guidance,
            "related_occupations": related_occupations,
            "job_count": len(jobs),
            "guidance_count": len(guidance),
        }

    def _extract_related_occupations(
        self,
        jobs: list[dict],
        exclude: str,
        occupation_catalog: dict | None = None,
        interest_profiles: list[dict] | None = None,
        onet_similarity_threshold: float = 0.85,
    ) -> list[dict]:
        """
        Extract related occupations from VietJobs job titles with O*NET fallback.

        Args:
            jobs: List of job results from VietJobs semantic search
            exclude: Occupation name to exclude from related list
            occupation_catalog: O*NET occupation catalog (code → {title, description})
            interest_profiles: O*NET RIASEC interest profiles for similarity matching
            onet_similarity_threshold: Minimum cosine similarity for O*NET fallback (default: 0.85)

        Returns:
            List of unique related occupations with frequency count
        """
        import re
        from collections import Counter

        exclude_lower = exclude.lower()
        title_counter = Counter()

        # Step 1: Extract from VietJobs job titles
        for job in jobs:
            job_title = job.get("job_title", "").strip()
            if not job_title:
                continue

            # Clean title: remove common modifiers
            cleaned = re.sub(
                r'\b(Senior|Junior|Lead|Principal|Manager|Director|Chief|Intern|Fresher|Part[- ]?time|Full[- ]?time|Freelance|Contract|Onsite|Remote|Hybrid)\b',
                '',
                job_title,
                flags=re.IGNORECASE
            ).strip()

            # Remove trailing punctuation and extra whitespace
            cleaned = re.sub(r'[\(\[].*?[\)\]]', '', cleaned).strip()
            cleaned = re.sub(r'\s+', ' ', cleaned).strip()

            # Skip if too short or matches exclude
            if len(cleaned) < 5 or cleaned.lower() == exclude_lower:
                continue

            title_counter[cleaned] += 1

        # Return VietJobs results if we have enough
        vietjobs_related = [
            {"title": title, "frequency": count, "source": "vietjobs"}
            for title, count in title_counter.most_common(8)
            if count >= 1
        ]

        if len(vietjobs_related) >= 3:
            logger.info(f"VietJobs provided {len(vietjobs_related)} related occupations")
            return vietjobs_related

        # Step 2: Fallback to O*NET RIASEC similarity
        if interest_profiles and occupation_catalog:
            onet_related = self._fallback_to_onet_similarity(
                exclude,
                interest_profiles,
                occupation_catalog,
                threshold=onet_similarity_threshold,
                top_k=5,
            )
            if onet_related:
                logger.info(f"VietJobs ({len(vietjobs_related)}) + O*NET ({len(onet_related)}) related occupations")
                return vietjobs_related + onet_related

        logger.info(f"Only {len(vietjobs_related)} related occupations from VietJobs")
        return vietjobs_related

    def _fallback_to_onet_similarity(
        self,
        target_occupation: str,
        interest_profiles: list[dict],
        occupation_catalog: dict,
        threshold: float = 0.85,
        top_k: int = 5,
    ) -> list[dict]:
        """
        Find similar occupations using O*NET RIASEC profile cosine similarity.

        Args:
            target_occupation: Current occupation name
            interest_profiles: List of O*NET interest profile entries
            occupation_catalog: Dict mapping onet_soc_code → {title, description}
            threshold: Minimum cosine similarity (default: 0.85 from benchmark)
            top_k: Maximum number of similar occupations to return

        Returns:
            List of similar occupations from O*NET
        """
        from math import sqrt

        # Find target occupation's RIASEC profile
        target_profile = None
        target_code = None

        # Match occupation title to O*NET code
        for code, occ_data in occupation_catalog.items():
            if occ_data.get("title", "").lower() == target_occupation.lower():
                target_code = code
                # Find matching interest profile
                for profile_entry in interest_profiles:
                    if profile_entry.get("onet_soc_code") == code:
                        target_profile = profile_entry.get("interest_profile", {})
                        break
                break

        if not target_profile:
            logger.debug(f"No O*NET RIASEC profile found for '{target_occupation}'")
            return []

        def cosine_similarity(vec1: dict, vec2: dict) -> float:
            """Calculate cosine similarity between two RIASEC profile dicts."""
            dimensions = sorted(set(vec1) | set(vec2))
            if not dimensions:
                return 0.0

            dot_product = sum(vec1.get(d, 0) * vec2.get(d, 0) for d in dimensions)
            norm1 = sqrt(sum(vec1.get(d, 0) ** 2 for d in dimensions))
            norm2 = sqrt(sum(vec2.get(d, 0) ** 2 for d in dimensions))

            if norm1 == 0 or norm2 == 0:
                return 0.0
            return dot_product / (norm1 * norm2)

        # Find most similar occupations
        similarities = []
        for profile_entry in interest_profiles:
            code = profile_entry.get("onet_soc_code")
            if code == target_code:
                continue

            other_profile = profile_entry.get("interest_profile", {})
            if not other_profile:
                continue

            similarity = cosine_similarity(target_profile, other_profile)

            if similarity >= threshold:
                title = occupation_catalog.get(code, {}).get("title", code)
                similarities.append({
                    "title": title,
                    "frequency": int(similarity * 10),
                    "similarity": round(similarity, 3),
                    "source": "onet",
                })

        similarities.sort(key=lambda x: x["similarity"], reverse=True)
        return similarities[:top_k]
