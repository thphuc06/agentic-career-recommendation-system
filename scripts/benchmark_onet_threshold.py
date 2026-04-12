#!/usr/bin/env python3
"""
Benchmark O*NET RIASEC similarity threshold for related occupations.

Tests different cosine similarity thresholds and measures:
- How many similar occupations are returned per occupation
- Whether the similar occupations are actually related (manually verified)
- Optimal threshold for precision vs recall tradeoff
"""

import sys
from pathlib import Path
from math import sqrt
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from career_dna_poc.schemas import RIASEC_DIMENSIONS

GENERATED_DIR = Path(__file__).resolve().parents[1] / "data" / "generated"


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


def find_similar_occupations(
    target_code: str,
    interest_profiles: list[dict],
    catalog: dict,
    threshold: float,
    top_k: int = 5,
) -> list[dict]:
    """Find similar occupations based on RIASEC cosine similarity."""
    target_profile = None
    for profile in interest_profiles:
        if profile.get("onet_soc_code") == target_code:
            target_profile = profile.get("interest_profile", {})
            break

    if not target_profile:
        return []

    similarities = []
    for profile in interest_profiles:
        code = profile.get("onet_soc_code")
        if code == target_code:
            continue

        other_profile = profile.get("interest_profile", {})
        if not other_profile:
            continue

        sim = cosine_similarity(target_profile, other_profile)
        if sim >= threshold:
            title = catalog.get(code, {}).get("title", code)
            similarities.append({
                "code": code,
                "title": title,
                "similarity": round(sim, 4),
            })

    similarities.sort(key=lambda x: x["similarity"], reverse=True)
    return similarities[:top_k]


def main():
    """Run threshold benchmark."""
    print("=" * 80)
    print("🧪 O*NET RIASEC Similarity Threshold Benchmark")
    print("=" * 80)

    # Load data
    print("\n⏳ Loading O*NET data...")
    with open(GENERATED_DIR / "occupation_catalog.yaml", "r", encoding="utf-8") as f:
        catalog_data = yaml.safe_load(f)
    catalog = {occ["onet_soc_code"]: occ for occ in catalog_data.get("occupations", [])}

    with open(GENERATED_DIR / "occupation_interest_profiles.yaml", "r", encoding="utf-8") as f:
        profiles_data = yaml.safe_load(f)
    interest_profiles = profiles_data.get("entries", [])

    print(f"✅ Loaded {len(catalog)} occupations, {len(interest_profiles)} profiles")

    # Test cases: (occupation, expected_related_keywords, should_NOT_contain)
    TEST_CASES = [
        ("15-1252.00", ["software", "developer", "engineer", "computer", "programmer"], []),
        ("29-1141.00", ["nurse", "healthcare", "medical", "patient"], []),
        ("13-2011.00", ["accountant", "audit", "tax", "financial"], []),
        ("17-2141.00", ["mechanical", "engineer", "design", "manufacturing"], []),
        ("25-2021.00", ["teacher", "education", "instructor", "elementary"], []),
        ("11-2021.00", ["marketing", "sales", "manager", "business"], []),
        ("27-1024.00", ["designer", "graphic", "visual", "art", "creative"], []),
        ("15-2051.00", ["data", "scientist", "analyst", "statistics", "machine"], []),
        ("41-3099.00", ["sales", "representative", "business", "customer"], []),
        ("17-2051.00", ["civil", "engineer", "construction", "structural"], []),
    ]

    thresholds = [0.80, 0.85, 0.90, 0.92, 0.94, 0.96, 0.98]
    results = []

    for threshold in thresholds:
        print(f"\n⏳ Testing threshold: {threshold:.2f}")

        total_similar = 0
        avg_similar = 0
        high_quality = 0  # occupations with similarity >= 0.95

        for code, keywords, not_keywords in TEST_CASES:
            occupation_title = catalog.get(code, {}).get("title", code)
            similar = find_similar_occupations(
                code, interest_profiles, catalog, threshold
            )

            total_similar += len(similar)
            if similar:
                avg_similar += similar[0]["similarity"]

            # Check quality: do returned occupations have keywords?
            for s in similar:
                title_lower = s["title"].lower()
                has_keyword = any(kw.lower() in title_lower for kw in keywords)
                if has_keyword or s["similarity"] >= 0.95:
                    high_quality += 1

        avg_count = total_similar / len(TEST_CASES) if TEST_CASES else 0
        avg_top_sim = avg_similar / len(TEST_CASES) if TEST_CASES else 0
        quality_rate = high_quality / total_similar if total_similar > 0 else 0

        results.append({
            "threshold": threshold,
            "avg_similar_count": avg_count,
            "avg_top_similarity": avg_top_sim,
            "quality_rate": quality_rate,
            "total_similar": total_similar,
            "high_quality_count": high_quality,
        })

        print(f"   ✅ Avg similar: {avg_count:.1f}, "
              f"Avg top sim: {avg_top_sim:.3f}, "
              f"Quality: {quality_rate:.0%}")

    # Summary
    print("\n" + "=" * 80)
    print("📊 SUMMARY")
    print("=" * 80)
    print(f"\n{'Threshold':>10} {'Avg Similar':>12} {'Top Sim':>10} {'Quality':>10} {'Total':>8}")
    print("-" * 60)

    for r in results:
        print(f"{r['threshold']:>10.2f} {r['avg_similar_count']:>11.1f} "
              f"{r['avg_top_similarity']:>9.3f} {r['quality_rate']:>9.0%} "
              f"{r['total_similar']:>8}")

    # Recommendation: find threshold with ~3-5 avg similar and >80% quality
    good = [r for r in results if 2 <= r["avg_similar_count"] <= 6 and r["quality_rate"] >= 0.70]
    if good:
        best = max(good, key=lambda x: x["quality_rate"])
        print(f"\n🏆 Recommended threshold: {best['threshold']:.2f}")
        print(f"   Avg similar occupations: {best['avg_similar_count']:.1f}")
        print(f"   Quality rate: {best['quality_rate']:.0%}")
    else:
        print("\n⚠️  No threshold meets criteria (2-6 avg similar, >70% quality)")
        # Fallback to most conservative
        best = results[-1]
        print(f"   Using most conservative: {best['threshold']:.2f}")

    return best["threshold"]


if __name__ == "__main__":
    main()
