#!/usr/bin/env python3
"""
Build FAISS indexes for RAG datasets using neural embeddings.

Creates vector indexes for:
1. VietJobs - for semantic job matching
2. Career Guidance - for semantic Q&A retrieval

Uses AITeamVN/Vietnamese_Embedding (neural) for high-quality Vietnamese + English
semantic matching. Falls back to TF-IDF if neural model fails to load.

Usage:
    python scripts/build_rag_indexes.py [--fallback tfidf] [--batch-size 32]
"""

import argparse
import json
import logging
from pathlib import Path

import pandas as pd
import numpy as np

# Add src to path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from career_dna_poc.rag.embedder import NeuralEmbedder, TFIDFEmbedder

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXTERNAL_DIR = PROJECT_ROOT / "data" / "external"
GENERATED_DIR = PROJECT_ROOT / "data" / "generated"
GENERATED_DIR.mkdir(parents=True, exist_ok=True)


def build_vietjobs_index(embedder, batch_size: int = 32):
    """Build FAISS index for VietJobs dataset."""
    logger.info("=" * 60)
    logger.info("Building VietJobs FAISS Index")
    logger.info("=" * 60)

    # Load dataset
    vietjobs_path = EXTERNAL_DIR / "vietjobs_raw.parquet"
    if not vietjobs_path.exists():
        logger.error(f"VietJobs dataset not found: {vietjobs_path}")
        logger.error("Run: python scripts/download_rag_datasets.py first")
        return False

    df = pd.read_parquet(vietjobs_path)
    logger.info(f"Loaded {len(df)} job postings")

    # Create searchable text for each job
    # Combine job_title + category + description for better semantic matching
    texts = []
    for _, row in df.iterrows():
        text_parts = []
        if pd.notna(row.get("job_title")):
            text_parts.append(str(row["job_title"]))
        if pd.notna(row.get("category")):
            text_parts.append(str(row["category"]))
        if pd.notna(row.get("description")):
            # Truncate description to keep it manageable
            desc = str(row["description"])[:500]
            text_parts.append(desc)

        texts.append(" ".join(text_parts))

    logger.info(f"Generated {len(texts)} text documents for embedding")

    # Generate embeddings
    if isinstance(embedder, NeuralEmbedder):
        embeddings = embedder.encode_texts(texts, batch_size=batch_size)
    else:
        # TF-IDF: fit and encode
        embeddings = embedder.fit_and_encode(texts)

    # Build FAISS index
    index = embedder.build_faiss_index(embeddings)

    # Save FAISS index
    index_path = GENERATED_DIR / "vietjobs_index.faiss"
    embedder.save_faiss_index(index, index_path)

    # Save model config (for neural) or vectorizer (for TF-IDF)
    if isinstance(embedder, NeuralEmbedder):
        config_path = GENERATED_DIR / "vietjobs_model_config.json"
        embedder.save_model_config(config_path)
    else:
        vectorizer_path = GENERATED_DIR / "tfidf_vectorizer.json"
        embedder.save_vectorizer(vectorizer_path)

    # Save metadata (parallel to index)
    # We need to keep this in sync with the index order
    metadata = []
    for idx, row in df.iterrows():
        metadata.append({
            "job_title": row.get("job_title", ""),
            "location": row.get("location", ""),
            "country": row.get("country", ""),
            "category": row.get("category", ""),
            "salary_min": float(row.get("salary_min", 0)) if pd.notna(row.get("salary_min")) else 0,
            "salary_max": float(row.get("salary_max", 0)) if pd.notna(row.get("salary_max")) else 0,
            "salary_avg": str(row.get("salary_avg", "")),
            "technical_skills": row.get("technical_skills", ""),
            "soft_skills": row.get("soft_skills", ""),
            "experience_required": row.get("experience_required", ""),
            "requirements_text": row.get("requirements_text", ""),
        })

    metadata_path = GENERATED_DIR / "vietjobs_metadata.json"
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)
    logger.info(f"Metadata saved to {metadata_path}")

    logger.info(f"✅ VietJobs index built: {len(df)} jobs indexed")
    return True


def build_career_guidance_index(embedder, batch_size: int = 32):
    """Build FAISS index for Career Guidance Q&A dataset."""
    logger.info("\n" + "=" * 60)
    logger.info("Building Career Guidance FAISS Index")
    logger.info("=" * 60)

    # Load dataset
    cg_path = EXTERNAL_DIR / "career_guidance_qa.json"
    if not cg_path.exists():
        logger.error(f"Career Guidance dataset not found: {cg_path}")
        logger.error("Run: python scripts/download_rag_datasets.py first")
        return False

    with open(cg_path, "r", encoding="utf-8") as f:
        qa_pairs = json.load(f)

    logger.info(f"Loaded {len(qa_pairs)} Q&A pairs")

    # Use instruction (question) as the searchable text
    texts = [qa["instruction"] for qa in qa_pairs]
    logger.info(f"Generated {len(texts)} question documents for embedding")

    # Generate embeddings
    if isinstance(embedder, NeuralEmbedder):
        embeddings = embedder.encode_texts(texts, batch_size=batch_size)
    else:
        # TF-IDF: fit and encode
        embeddings = embedder.fit_and_encode(texts)

    # Build FAISS index
    index = embedder.build_faiss_index(embeddings)

    # Save FAISS index
    index_path = GENERATED_DIR / "career_guidance_index.faiss"
    embedder.save_faiss_index(index, index_path)

    # Save model config (for neural) or vectorizer (for TF-IDF)
    if isinstance(embedder, NeuralEmbedder):
        config_path = GENERATED_DIR / "career_guidance_model_config.json"
        embedder.save_model_config(config_path)
    else:
        vectorizer_path = GENERATED_DIR / "tfidf_vectorizer_guidance.json"
        embedder.save_vectorizer(vectorizer_path)

    # Save metadata (Q&A pairs parallel to index)
    metadata_path = GENERATED_DIR / "career_guidance_metadata.json"
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(qa_pairs, f, ensure_ascii=False, indent=2)
    logger.info(f"Metadata saved to {metadata_path}")

    logger.info(f"✅ Career Guidance index built: {len(qa_pairs)} Q&As indexed")
    return True


def main():
    """Build all FAISS indexes."""
    parser = argparse.ArgumentParser(description="Build FAISS indexes for RAG datasets")
    parser.add_argument(
        "--fallback",
        choices=["tfidf"],
        help="Use TF-IDF fallback instead of neural embeddings",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=32,
        help="Batch size for neural embedding encoding (default: 32)",
    )
    args = parser.parse_args()

    logger.info("🚀 Starting FAISS Index Building")
    logger.info(f"External data: {EXTERNAL_DIR}")
    logger.info(f"Generated data: {GENERATED_DIR}\n")

    # Initialize embedder
    if args.fallback == "tfidf":
        logger.info("📊 Using TF-IDF fallback embedder")
        embedder = TFIDFEmbedder()
    else:
        logger.info("🧠 Using neural embedding model: AITeamVN/Vietnamese_Embedding")
        try:
            embedder = NeuralEmbedder()
            logger.info("✅ Neural embedder loaded successfully")
        except Exception as e:
            logger.error(f"❌ Failed to load neural embedder: {e}")
            logger.error("Falling back to TF-IDF...")
            embedder = TFIDFEmbedder()

    success_count = 0

    # Build VietJobs index
    if build_vietjobs_index(embedder, batch_size=args.batch_size):
        success_count += 1

    # Build Career Guidance index
    if build_career_guidance_index(embedder, batch_size=args.batch_size):
        success_count += 1

    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("📋 Index Building Summary")
    logger.info("=" * 60)
    logger.info(f"Embedder type: {type(embedder).__name__}")
    logger.info(f"Successfully built: {success_count}/2 indexes")

    if success_count == 2:
        logger.info("\n✅ All FAISS indexes built successfully!")
        logger.info(f"\nGenerated files:")
        logger.info(f"  - {GENERATED_DIR / 'vietjobs_index.faiss'}")
        logger.info(f"  - {GENERATED_DIR / 'vietjobs_metadata.json'}")
        logger.info(f"  - {GENERATED_DIR / 'career_guidance_index.faiss'}")
        logger.info(f"  - {GENERATED_DIR / 'career_guidance_metadata.json'}")
        if isinstance(embedder, NeuralEmbedder):
            logger.info(f"  - {GENERATED_DIR / 'vietjobs_model_config.json'}")
            logger.info(f"  - {GENERATED_DIR / 'career_guidance_model_config.json'}")
        logger.info("\nNext step: Test semantic retrieval")
    else:
        logger.warning("\n⚠️ Some indexes failed to build.")
        logger.warning("Check errors above and retry.")

    return success_count == 2


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
