#!/usr/bin/env python3
"""
Download and preprocess datasets for RAG enhancement.

Datasets:
1. VietJobs (dinhieufam/VietJobs) - 48K Vietnamese job postings
2. Career Guidance (VamshiSurya/Career-Guidance) - 1,785 Q&A pairs

Usage:
    python scripts/download_rag_datasets.py
"""

import json
from pathlib import Path

from datasets import load_dataset
from huggingface_hub import snapshot_download

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXTERNAL_DIR = PROJECT_ROOT / "data" / "external"
EXTERNAL_DIR.mkdir(parents=True, exist_ok=True)


def download_vietjobs():
    """Download VietJobs dataset from HuggingFace."""
    print("=" * 60)
    print("Downloading VietJobs Dataset (dinhieufam/VietJobs)")
    print("=" * 60)
    
    try:
        # Load dataset from HuggingFace
        dataset = load_dataset("dinhieufam/VietJobs")
        
        # Get the train split (should be the only split)
        if "train" in dataset:
            df = dataset["train"].to_pandas()
        else:
            # If no train split, use first available
            first_split = list(dataset.keys())[0]
            df = dataset[first_split].to_pandas()
        
        print(f"✅ Loaded {len(df)} job postings")
        print(f"   Columns: {list(df.columns)}")
        
        # Save as parquet
        output_path = EXTERNAL_DIR / "vietjobs_raw.parquet"
        df.to_parquet(output_path, index=False)
        print(f"✅ Saved to {output_path}")
        
        # Also save sample as JSON for inspection
        sample_path = EXTERNAL_DIR / "vietjobs_sample.json"
        sample = df.head(10).to_dict(orient="records")
        with open(sample_path, "w", encoding="utf-8") as f:
            json.dump(sample, f, ensure_ascii=False, indent=2, default=str)
        print(f"✅ Saved sample to {sample_path}")
        
        # Print data quality report
        print("\n📊 Data Quality Report:")
        print(f"   Total rows: {len(df)}")
        print(f"   Null job_title: {df['job_title'].isnull().sum()}")
        print(f"   Null salary: {df['salary'].isnull().sum()}")
        print(f"   Null location: {df['location'].isnull().sum()}")
        print(f"   Null technical_skills: {df['technical_skills'].isnull().sum() if 'technical_skills' in df.columns else 'N/A'}")
        print(f"   Categories: {df['category'].nunique() if 'category' in df.columns else 'N/A'}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error downloading VietJobs: {e}")
        import traceback
        traceback.print_exc()
        return False


def download_career_guidance():
    """Download Career Guidance Q&A dataset from HuggingFace."""
    print("\n" + "=" * 60)
    print("Downloading Career Guidance Dataset (VamshiSurya/Career-Guidance)")
    print("=" * 60)
    
    try:
        # Load dataset from HuggingFace
        dataset = load_dataset("VamshiSurya/Career-Guidance")
        
        # Get the train split
        if "train" in dataset:
            df = dataset["train"].to_pandas()
        else:
            first_split = list(dataset.keys())[0]
            df = dataset[first_split].to_pandas()
        
        print(f"✅ Loaded {len(df)} Q&A pairs")
        print(f"   Columns: {list(df.columns)}")
        
        # Save as JSON
        output_path = EXTERNAL_DIR / "career_guidance_qa.json"
        records = df.to_dict(orient="records")
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False, indent=2)
        print(f"✅ Saved to {output_path}")
        
        # Print sample
        print("\n📊 Sample Q&A:")
        for i, row in df.head(3).iterrows():
            print(f"\n   Q: {row.get('instruction', 'N/A')[:100]}...")
            print(f"   A: {row.get('response', 'N/A')[:150]}...")
        
        # Print data quality report
        print(f"\n📊 Data Quality Report:")
        print(f"   Total Q&A pairs: {len(df)}")
        print(f"   Null instructions: {df.get('instruction', df.iloc[0] if len(df) > 0 else None).isnull().sum() if hasattr(df.get('instruction', None), 'isnull') else 'N/A'}")
        print(f"   Null responses: {df.get('response', df.iloc[0] if len(df) > 0 else None).isnull().sum() if hasattr(df.get('response', None), 'isnull') else 'N/A'}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error downloading Career Guidance: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Download all datasets."""
    print("🚀 Starting RAG Dataset Download")
    print(f"   Target directory: {EXTERNAL_DIR}\n")
    
    success_count = 0
    
    # Download VietJobs
    if download_vietjobs():
        success_count += 1
    
    # Download Career Guidance
    if download_career_guidance():
        success_count += 1
    
    # Summary
    print("\n" + "=" * 60)
    print("📋 Download Summary")
    print("=" * 60)
    print(f"   Successfully downloaded: {success_count}/2 datasets")
    print(f"   Files saved to: {EXTERNAL_DIR}")
    
    if success_count == 2:
        print("\n✅ All datasets downloaded successfully!")
        print("\nNext step: Build FAISS indexes")
        print("   Run: python scripts/build_rag_indexes.py")
    else:
        print("\n⚠️ Some datasets failed to download.")
        print("   Check errors above and retry.")
    
    return success_count == 2


if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)
