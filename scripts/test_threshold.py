#!/usr/bin/env python3
"""
Find optimal VietJobs similarity threshold.
Tests thresholds from 0.20 to 0.40 and measures precision/recall tradeoff.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from career_dna_poc.rag.retriever import SemanticRetriever

GENERATED_DIR = Path(__file__).resolve().parents[1] / "data" / "generated"

# Test cases: (occupation, definitely_relevant_keywords, somewhat_relevant)
TEST_CASES = [
    ("Software Developers", 
     ["developer", "software", "lập trình", "programmer"], 
     ["engineer", "backend", "frontend"]),
    ("Registered Nurses", 
     ["điều dưỡng", "y tá", "nurse"], 
     ["bệnh viện", "chăm sóc", "sức khỏe"]),
    ("Accountants and Auditors", 
     ["kế toán", "accountant", "kiểm toán"], 
     ["tài chính", "finance", "thuế"]),
    ("Mechanical Engineers", 
     ["cơ khí", "mechanical", "kỹ sư"], 
     ["engineer", "thiết kế", "chế tạo"]),
    ("Graphic Designers", 
     ["designer", "thiết kế", "graphic"], 
     ["photoshop", "illustrator", "UI"]),
    ("Data Scientists", 
     ["data scientist", "phân tích dữ liệu", "machine learning"], 
     ["AI", "analytics", "python"]),
    ("Elementary School Teachers", 
     ["giáo viên", "teacher", "giảng dạy"], 
     ["sư phạm", "giáo dục", "dạy học"]),
    ("Sales Representatives", 
     ["sales", "bán hàng", "kinh doanh"], 
     ["trading", "customer", "client"]),
]

def test_threshold(threshold: float) -> dict:
    """Test a specific threshold value."""
    retriever = SemanticRetriever.load(GENERATED_DIR)
    
    results = []
    total_relevant = 0
    total_retrieved = 0
    total_true_positives = 0
    
    for occupation, must_have, nice_to_have in TEST_CASES:
        all_results = retriever.search_vietjobs(occupation, top_k=50)
        
        # Apply threshold
        filtered = [r for r in all_results if r.get("similarity_score", 0) >= threshold]
        
        # Check quality
        true_positives = 0
        false_positives = 0
        
        for r in filtered:
            job_title = r.get("job_title", "").lower()
            desc = r.get("description", "").lower() if r.get("description") else ""
            text = f"{job_title} {desc}"
            
            # Check if matches any must_have or nice_to_have keyword
            has_must = any(kw.lower() in text for kw in must_have)
            has_nice = any(kw.lower() in text for kw in nice_to_have)
            
            if has_must or has_nice:
                true_positives += 1
            else:
                false_positives += 1
        
        precision = true_positives / len(filtered) if filtered else 0
        recall = true_positives / 10  # Assume top 10 should be relevant
        
        results.append({
            "occupation": occupation,
            "total_results": len(all_results),
            "filtered_count": len(filtered),
            "true_positives": true_positives,
            "false_positives": false_positives,
            "precision": precision,
            "recall": recall,
        })
        
        total_retrieved += len(filtered)
        total_true_positives += true_positives
    
    # Overall metrics
    overall_precision = total_true_positives / total_retrieved if total_retrieved else 0
    overall_recall = total_true_positives / (len(TEST_CASES) * 10)
    
    return {
        "threshold": threshold,
        "overall_precision": overall_precision,
        "overall_recall": overall_recall,
        "f1_score": 2 * (overall_precision * overall_recall) / (overall_precision + overall_recall) if (overall_precision + overall_recall) > 0 else 0,
        "total_retrieved": total_retrieved,
        "total_true_positives": total_true_positives,
        "per_occupation": results,
    }

def main():
    """Test multiple thresholds."""
    print("=" * 80)
    print("🔍 VietJobs Similarity Threshold Optimization")
    print("=" * 80)
    
    thresholds = [0.20, 0.22, 0.24, 0.26, 0.28, 0.30, 0.32, 0.34, 0.36, 0.38, 0.40]
    results = []
    
    for t in thresholds:
        print(f"\n⏳ Testing threshold: {t:.2f}")
        result = test_threshold(t)
        results.append(result)
        print(f"   ✅ Precision: {result['overall_precision']:.2%}, Recall: {result['overall_recall']:.2%}, F1: {result['f1_score']:.2%}")
        print(f"   📊 Retrieved: {result['total_retrieved']}, True Positives: {result['total_true_positives']}")
    
    # Summary table
    print("\n" + "=" * 80)
    print("📊 SUMMARY")
    print("=" * 80)
    print(f"\n{'Threshold':>10} {'Precision':>12} {'Recall':>10} {'F1 Score':>10} {'Retrieved':>10} {'True Pos':>10}")
    print("-" * 80)
    
    for r in results:
        print(f"{r['threshold']:>10.2f} {r['overall_precision']:>11.2%} {r['overall_recall']:>9.2%} {r['f1_score']:>9.2%} {r['total_retrieved']:>10} {r['total_true_positives']:>10}")
    
    # Find best threshold
    best = max(results, key=lambda x: x['f1_score'])
    print(f"\n🏆 Best threshold: {best['threshold']:.2f} (F1={best['f1_score']:.2%})")
    
    # Find minimum threshold with acceptable precision (>60%)
    acceptable = [r for r in results if r['overall_precision'] >= 0.60]
    if acceptable:
        min_acceptable = min(acceptable, key=lambda x: x['threshold'])
        print(f"✅ Min threshold with >60% precision: {min_acceptable['threshold']:.2f} (Precision={min_acceptable['overall_precision']:.2%})")
    else:
        print("⚠️  No threshold achieves 60% precision")
    
    # Recommendation
    print(f"\n💡 RECOMMENDATION:")
    print(f"   Use threshold: {best['threshold']:.2f}")
    print(f"   Expected: {best['overall_precision']:.0%} precision, {best['overall_recall']:.0%} recall")
    
    return best['threshold']

if __name__ == "__main__":
    main()
