#!/usr/bin/env python3
"""
Benchmark RAG retrieval quality.

Tests:
1. O*NET occupation names → VietJobs matching quality
2. Career Guidance Q&A relevance for various occupations
3. Skill extraction accuracy
4. Salary data reasonableness

Usage:
    python scripts/benchmark_retrieval.py
"""

import json
import sys
from pathlib import Path
from time import time

import yaml

# Add src to path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from career_dna_poc.rag.retriever import SemanticRetriever
from career_dna_poc.rag.aggregator import VietJobsAggregator

PROJECT_ROOT = Path(__file__).resolve().parents[1]
GENERATED_DIR = PROJECT_ROOT / "data" / "generated"


# Test cases: O*NET occupations → Expected VietJobs keywords
TEST_CASES = [
    # (O*NET occupation, expected_keywords, category_hint)
    ("Software Developers", ["developer", "software", "programmer", "engineer"], "IT"),
    ("Registered Nurses", ["y tá", "điều dưỡng", "nurse", "bệnh viện"], "Healthcare"),
    ("Accountants and Auditors", ["kế toán", "accountant", "audit", "kiểm toán"], "Finance"),
    ("Mechanical Engineers", ["cơ khí", "mechanical", "engineer", "kỹ sư"], "Engineering"),
    ("Elementary School Teachers", ["giáo viên", "teacher", "giảng dạy", "sư phạm"], "Education"),
    ("Marketing Managers", ["marketing", "tiếp thị", "quảng cáo", "digital marketing"], "Marketing"),
    ("Graphic Designers", ["designer", "thiết kế", "graphic", "UI/UX", "design"], "Design"),
    ("Data Scientists", ["data scientist", "phân tích dữ liệu", "machine learning", "AI"], "IT"),
    ("Sales Representatives", ["sales", "bán hàng", "kinh doanh", "trading"], "Sales"),
    ("Civil Engineers", ["xây dựng", "civil engineer", "kỹ sư xây dựng", "construction"], "Engineering"),
]


def test_occupation_retrieval(retriever: SemanticRetriever, occupation: str, expected_keywords: list[str], description: str | None = None) -> dict:
    """
    Test how well an occupation maps to VietJobs.

    Args:
        retriever: Semantic retriever instance
        occupation: O*NET occupation name
        expected_keywords: Keywords that should match
        description: Optional O*NET description for multi-query

    Returns:
        Dict with retrieval quality metrics
    """
    results = retriever.search_vietjobs(occupation, top_k=20, description=description)

    if not results:
        return {
            "occupation": occupation,
            "status": "FAIL",
            "job_count": 0,
            "keyword_match_rate": 0,
            "avg_similarity": 0,
            "top_jobs": [],
        }

    # Check keyword matching
    matched_keywords = set()
    total_keywords = len(expected_keywords)

    for result in results:
        job_title = result.get("job_title", "").lower()
        description = result.get("description", "").lower() if result.get("description") else ""
        text = f"{job_title} {description}"

        for keyword in expected_keywords:
            if keyword.lower() in text:
                matched_keywords.add(keyword)

    keyword_match_rate = len(matched_keywords) / total_keywords if total_keywords > 0 else 0

    # Calculate average similarity
    avg_similarity = sum(r.get("similarity_score", 0) for r in results) / len(results)

    # Check job relevance (manual check - top 5 should be relevant)
    relevant_count = 0
    for result in results[:5]:
        job_title = result.get("job_title", "").lower()
        if any(kw.lower() in job_title for kw in expected_keywords):
            relevant_count += 1

    relevance_rate = relevant_count / 5

    return {
        "occupation": occupation,
        "status": "PASS" if keyword_match_rate > 0.5 and relevance_rate > 0.6 else "WARN",
        "job_count": len(results),
        "keyword_match_rate": round(keyword_match_rate, 2),
        "avg_similarity": round(avg_similarity, 3),
        "relevance_rate_top5": round(relevance_rate, 2),
        "matched_keywords": list(matched_keywords),
        "missing_keywords": [kw for kw in expected_keywords if kw not in matched_keywords],
        "top_jobs": [r.get("job_title", "") for r in results[:3]],
    }


def test_guidance_retrieval(retriever: SemanticRetriever, occupation: str) -> dict:
    """Test career guidance retrieval for an occupation."""
    query = f"career advice for {occupation}"
    results = retriever.search_guidance(query, top_k=3)

    if not results:
        return {
            "occupation": occupation,
            "status": "FAIL",
            "qa_count": 0,
        }

    # Check if Q&As are somewhat relevant (contain occupation-related terms)
    relevant_count = 0
    occupation_keywords = occupation.lower().split()

    for result in results:
        instruction = result.get("instruction", "").lower()
        response = result.get("response", "").lower()
        text = f"{instruction} {response}"

        # Check for general career terms
        if any(kw in text for kw in ["career", "engineer", "developer", "skill", "job", "profession"]):
            relevant_count += 1

    relevance_rate = relevant_count / len(results)

    return {
        "occupation": occupation,
        "status": "PASS" if relevance_rate > 0.5 else "WARN",
        "qa_count": len(results),
        "relevance_rate": round(relevance_rate, 2),
        "top_questions": [r.get("instruction", "")[:80] for r in results],
    }


def test_aggregation_quality(retriever: SemanticRetriever, occupation: str) -> dict:
    """Test market data aggregation quality."""
    results = retriever.search_vietjobs(occupation, top_k=20)
    aggregator = VietJobsAggregator(results)
    market = aggregator.aggregate()

    salary = market.get("salary", {})
    avg_salary_vnd = salary.get("avg", 0)

    # Reasonable salary check (Vietnam: 5M - 100M VND/month is reasonable)
    salary_reasonable = 5_000_000 <= avg_salary_vnd <= 100_000_000 if avg_salary_vnd > 0 else False

    # Check if skills were extracted
    tech_skills = market.get("top_technical_skills", [])
    soft_skills = market.get("top_soft_skills", [])

    return {
        "occupation": occupation,
        "job_count": market.get("job_count", 0),
        "avg_salary_vnd": avg_salary_vnd,
        "salary_reasonable": salary_reasonable,
        "tech_skills_extracted": len(tech_skills),
        "soft_skills_extracted": len(soft_skills),
        "top_locations": market.get("top_locations", [])[:3],
        "top_tech_skills": tech_skills[:5],
        "top_soft_skills": soft_skills[:5],
    }


def main():
    """Run benchmark suite - compare old vs new approach."""
    print("=" * 80)
    print("🧪 RAG Retrieval Benchmark Suite - Multi-Query vs Title-Only")
    print("=" * 80)

    # Load retriever
    print("\n⏳ Loading semantic retriever...")
    start = time()
    retriever = SemanticRetriever.load(GENERATED_DIR)
    load_time = time() - start
    print(f"✅ Loaded in {load_time:.2f}s")

    # Load occupation catalog for descriptions
    print("\n⏳ Loading O*NET catalog...")
    catalog_path = PROJECT_ROOT / "data" / "generated" / "occupation_catalog.yaml"
    with open(catalog_path, "r", encoding="utf-8") as f:
        catalog_data = yaml.safe_load(f)

    occ_catalog = {}
    for occ in catalog_data.get("occupations", []):
        occ_catalog[occ["title"]] = occ.get("description", "")

    print(f"✅ Loaded {len(occ_catalog)} occupation descriptions")

    # Test cases with descriptions
    test_cases_with_desc = []
    for occupation, keywords, _ in TEST_CASES:
        description = occ_catalog.get(occupation, "")
        test_cases_with_desc.append((occupation, keywords, description))

    # TEST 1: OLD APPROACH (title only)
    print("\n" + "=" * 80)
    print("📊 TEST 1A: OLD APPROACH - Title-Only Search")
    print("=" * 80)

    old_results = []
    for occupation, keywords, _ in TEST_CASES:
        print(f"\n  Testing: {occupation}")
        result = test_occupation_retrieval(retriever, occupation, keywords, description=None)
        old_results.append(result)

        status_icon = "✅" if result["status"] == "PASS" else "⚠️"
        print(f"    {status_icon} {result['status']}: "
              f"{result['job_count']} jobs, "
              f"keyword_match={result['keyword_match_rate']:.0%}, "
              f"relevance_top5={result['relevance_rate_top5']:.0%}")

    # TEST 2: NEW APPROACH (title + description)
    print("\n" + "=" * 80)
    print("📊 TEST 1B: NEW APPROACH - Multi-Query (Title + Description)")
    print("=" * 80)

    new_results = []
    for occupation, keywords, description in test_cases_with_desc:
        print(f"\n  Testing: {occupation}")
        result = test_occupation_retrieval(retriever, occupation, keywords, description=description)
        new_results.append(result)

        status_icon = "✅" if result["status"] == "PASS" else "⚠️"
        has_desc = " ✅" if description else " ⏭️"
        print(f"    {status_icon}{has_desc} {result['status']}: "
              f"{result['job_count']} jobs, "
              f"keyword_match={result['keyword_match_rate']:.0%}, "
              f"relevance_top5={result['relevance_rate_top5']:.0%}")
        if result.get("top_jobs"):
            print(f"    📋 Top jobs: {', '.join(result['top_jobs'][:3])}")

    # COMPARISON
    print("\n" + "=" * 80)
    print("📈 COMPARISON: Old vs New")
    print("=" * 80)

    print(f"\n{'Occupation':<30} {'Old KW%':>8} {'New KW%':>8} {'Δ':>6} {'Old Rel%':>8} {'New Rel%':>8} {'Δ':>6}")
    print("-" * 80)

    improvements = []
    for old, new in zip(old_results, new_results):
        kw_delta = new["keyword_match_rate"] - old["keyword_match_rate"]
        rel_delta = new["relevance_rate_top5"] - old["relevance_rate_top5"]

        improvements.append({
            "occupation": old["occupation"],
            "old_kw": old["keyword_match_rate"],
            "new_kw": new["keyword_match_rate"],
            "kw_delta": kw_delta,
            "old_rel": old["relevance_rate_top5"],
            "new_rel": new["relevance_rate_top5"],
            "rel_delta": rel_delta,
        })

        kw_sign = "+" if kw_delta > 0 else ""
        rel_sign = "+" if rel_delta > 0 else ""
        print(f"{old['occupation']:<30} {old['keyword_match_rate']:>7.0%} {new['keyword_match_rate']:>7.0%} {kw_sign}{kw_delta:>+.0%}  {old['relevance_rate_top5']:>7.0%} {new['relevance_rate_top5']:>7.0%} {rel_sign}{rel_delta:>+.0%}")

    # Summary
    avg_old_kw = sum(r["keyword_match_rate"] for r in old_results) / len(old_results)
    avg_new_kw = sum(r["keyword_match_rate"] for r in new_results) / len(new_results)
    avg_old_rel = sum(r["relevance_rate_top5"] for r in old_results) / len(old_results)
    avg_new_rel = sum(r["relevance_rate_top5"] for r in new_results) / len(new_results)

    improved_count = sum(1 for imp in improvements if imp["kw_delta"] > 0)
    degraded_count = sum(1 for imp in improvements if imp["kw_delta"] < 0)
    same_count = sum(1 for imp in improvements if imp["kw_delta"] == 0)

    print(f"\n{'AVERAGE':<30} {avg_old_kw:>7.0%} {avg_new_kw:>7.0%} {'+' if avg_new_kw > avg_old_kw else ''}{(avg_new_kw - avg_old_kw):>+.0%}  {avg_old_rel:>7.0%} {avg_new_rel:>7.0%} {'+' if avg_new_rel > avg_old_rel else ''}{(avg_new_rel - avg_old_rel):>+.0%}")

    print(f"\n📊 Summary:")
    print(f"   ✅ Improved: {improved_count}/{len(improvements)}")
    print(f"   ⏸️  Same: {same_count}/{len(improvements)}")
    print(f"   ❌ Degraded: {degraded_count}/{len(improvements)}")

    # Save detailed results
    output_path = GENERATED_DIR / "benchmark_comparison.json"
    benchmark_data = {
        "old_approach": old_results,
        "new_approach": new_results,
        "comparison": improvements,
        "summary": {
            "old_avg_keyword_match": round(avg_old_kw, 3),
            "new_avg_keyword_match": round(avg_new_kw, 3),
            "old_avg_relevance": round(avg_old_rel, 3),
            "new_avg_relevance": round(avg_new_rel, 3),
            "improved_count": improved_count,
            "degraded_count": degraded_count,
            "same_count": same_count,
        },
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(benchmark_data, f, ensure_ascii=False, indent=2)

    print(f"\n📄 Detailed comparison saved to: {output_path}")
    print("=" * 80)


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
