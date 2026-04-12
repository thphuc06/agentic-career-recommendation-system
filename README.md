# Career DNA Vietnam - AI Career Guidance Platform

An occupation-first, deterministic career recommendation system enhanced with RAG (Retrieval-Augmented Generation) for explainable, localized career guidance tailored to the Vietnamese job market.

## 🎯 What It Does

1. **Assessment**: Users complete validated psychometric assessments:
   - **RIASEC** (30 items) - O*NET Interest Profiler (official instrument)
   - **Big Five** (20 items) - Mini-IPIP (validated scale)
   - **EQ** (SJT-style) - Situational Judgment Test
2. **Deterministic Scoring**: Pearson correlation (RIASEC) + Euclidean similarity (Big Five) ranks 1,016 O*NET occupations
3. **RAG Enhancement**: Semantic retrieval from 48K Vietnamese jobs + career guidance adds market context, skills, and narratives
4. **Output**: Top-K occupations with scores, Vietnamese narratives, and market data

## 📊 Features

### Core Assessment
- **Official psychometric instruments**:
  | Assessment | Instrument | Items | Version |
  |------------|-----------|-------|---------|
  | **RIASEC** | O*NET Interest Profiler | 30 | `onet-ip-30-official-v1` |
  | **Big Five** | Mini-IPIP | 20 | `mini-ipip-20-official-v1` |
  | **EQ** | SJT-style | Varies | Research-based |
- **Deterministic scoring**:
  - Pearson correlation for RIASEC interest matching
  - Euclidean similarity for Big Five work-style fit (80%) + EQ (20%)
  - Weighted formula: `interest_fit (60%) + work_fit (20%) + market_fit (20%)`
- **Generated O*NET artifacts** from raw Excel sources (`data/generated/`):
  - `occupation_catalog.yaml` — 1,016 occupations from `Occupation Data.xlsx`
  - `occupation_interest_profiles.yaml` — RIASEC profiles from `Interests.xlsx`
  - `occupation_workstyles_raw.yaml` — Work styles from `Work Styles.xlsx`
  - `occupation_workfit_profiles.yaml` — Big Five + EQ derived from work-style mapping
- **Versioned assessment fixtures** with explicit scoring contracts

### RAG Enhancement Layer
- **Semantic retrieval** using neural embeddings:
  - **Model**: `AITeamVN/Vietnamese_Embedding` (fine-tuned from BAAI/bge-m3)
  - **Dimensions**: 1024 | **Quality**: 0.818 MRR@10 on Vietnamese retrieval
- **Vietnam market context** from 48,092 real job postings (VietJobs dataset):
  - Job demand counts, salary ranges, top locations
  - Technical skills, soft skills, experience requirements
- **Career guidance** from 1,785 Q&A pairs with relevance filtering (threshold 0.6)

### Skills System (3-Tier)

| Tier | Source | Language | Color | Purpose |
|------|--------|----------|-------|---------|
| **🟣 O*NET Skills** | Occupation descriptions | English | Purple | Standardized occupational competencies |
| **🟢 Technical Skills** | VietJobs market demand | VN + EN | Teal | What employers actually require |
| **🟠 Soft Skills** | VietJobs soft skills | Vietnamese | Amber | Interpersonal competencies |

Skills are deduplicated case-insensitively and displayed in separate UI sections.

### Related Occupations (Dual-Source)

1. **VietJobs job titles** (primary, teal) - Extracted from real Vietnamese job postings
2. **O*NET RIASEC fallback** (purple, similarity ≥ 0.85) - For occupations with few VietJobs matches

Uses cosine similarity on RIASEC profiles - no vector DB needed.

### Modern UI

- **Loading overlay** with 6 animated phases:
  1. 📊 Scoring RIASEC + Big Five + EQ
  2. 🎯 Ranking 1,016 occupations
  3. 🔍 Searching 48,000+ jobs
  4. 🛠️ Extracting skills & salary data
  5. 💡 Retrieving career guidance
  6. 📝 Generating Vietnamese analysis
- **Responsive design** - Mobile-friendly with smooth animations
- **Language toggle** - Vietnamese / English
- **Rich narratives** - Market stats, skills, career roadmap, expert guidance

## Generated Artifacts

The offline transformation pipeline (`scripts/generate_onet_artifacts.py`) reads the 3 O*NET Excel source files and produces versioned YAML artifacts:

```bash
python scripts/generate_onet_artifacts.py
```

Runtime **prefers generated artifacts** over hand-authored fixtures. If generated files are missing, it falls back to `data/fixtures/`.

> **Note:** The Excel source files (`*.xlsx`) are gitignored to keep the repo small. The generated YAML artifacts in `data/generated/` contain all the data needed to run the system.

## RAG Enhancement Layer

The RAG layer enhances deterministic recommendations with explainable Vietnamese narratives and Vietnam market context:

### Architecture

```
User Assessment → Deterministic Scoring → Top-K Occupations
                                              ↓
                                    RAG Enhancement Layer
                                    ├─ Semantic search VietJobs (48K jobs)
                                    ├─ Aggregate market stats
                                    ├─ Retrieve career guidance Q&As
                                    ├─ Generate Vietnamese narrative
                                    └─ Attach to candidate output
                                              ↓
                              Enhanced Recommendations + Narratives
```

### Datasets

| Dataset | Source | Size | Purpose |
|---------|--------|------|---------|
| VietJobs | HuggingFace (`dinhieufam/VietJobs`) | 48,092 jobs | Vietnam market context (salary, demand, skills) |
| Career Guidance | HuggingFace (`VamshiSurya/Career-Guidance`) | 1,785 Q&As | Career advice, skills needed, career paths |

### Embedding Model

- **Model**: `AITeamVN/Vietnamese_Embedding` (fine-tuned from BAAI/bge-m3)
- **Dimensions**: 1024
- **Languages**: Vietnamese + English (100+ languages)
- **Quality**: 0.818 MRR@10 on Vietnamese retrieval (vs 0.682 for base BGE-M3)
- **Hardware**: ~2GB VRAM, runs on RTX 5060 8GB with CUDA 12.8

### Building FAISS Indexes

```bash
# Download datasets (first time only)
python scripts/download_rag_datasets.py

# Build indexes with GPU acceleration (fast, ~15 min)
python scripts/build_rag_indexes.py

# Or use CPU (slower, ~45-60 min)
python scripts/build_rag_indexes.py --batch-size 32

# Or fall back to TF-IDF (keyword-only, less accurate but works immediately)
python scripts/build_rag_indexes.py --fallback tfidf
```

Generated files go to `data/generated/`:
- `vietjobs_index.faiss` (~200MB) + `vietjobs_metadata.json` (~27MB)
- `career_guidance_index.faiss` (~7MB) + `career_guidance_metadata.json` (~550KB)
- `*_model_config.json` files (model metadata for later loading)

See `AGENT_HANDOFF_RAG.md` for detailed implementation notes and troubleshooting.

## Quick start

### Option 1: Using `.venv` (Recommended)

```bash
python -m venv .venv
.venv\Scripts\activate

# Install dependencies
pip install -e .[dev]
pip install torch --index-url https://download.pytorch.org/whl/cu128
pip install sentence-transformers faiss-cpu

# First-time setup
python scripts/download_rag_datasets.py
python scripts/build_rag_indexes.py

# Start server (UI at http://127.0.0.1:8000)
career-dna-poc serve --reload
```

### Option 2: Using Python 3.12 directly (Dependencies pre-installed)

```cmd
:: All dependencies already installed in Python 3.12
set PYTHONPATH=C:\HCMUS\OMX\career-dna-vietnam-platform\src

:: Start server
python -m career_dna_poc.cli serve --reload

:: Or run demo
python -m career_dna_poc.cli demo
```

### ⚠️ Python Version Note

This project uses **Python 3.12**. If you have multiple Python versions installed:
- Use `C:\Users\phuct\AppData\Local\Programs\Python\Python312\python.exe` explicitly
- Avoid Python 3.14 (dependencies installed in 3.12)

## 🧪 Testing

### Unit Tests
```bash
pytest
```

### RAG Retrieval Benchmark
Tests semantic search quality across 10 occupations:
```bash
python scripts/benchmark_retrieval.py
```

### O*NET Fallback Threshold Benchmark
Determines optimal cosine similarity threshold (current: 0.85):
```bash
python scripts/benchmark_onet_threshold.py
```

### VietJobs Similarity Threshold Benchmark
Determines minimum safe similarity threshold (current: 0.25):
```bash
python scripts/test_threshold.py
```

## 💻 Hardware Requirements

| Component | Minimum | Recommended | Current Setup |
|-----------|---------|-------------|---------------|
| **GPU** | None (CPU-only OK) | 4GB VRAM | RTX 5060 8GB (CUDA 12.8) |
| **RAM** | 8GB | 16GB | 32GB |
| **CPU** | Any modern CPU | i5 or better | i5-14600KF |
| **Storage** | 500MB free | 2GB free | Plenty |

### Performance Notes

| Operation | CPU Time | GPU Time |
|-----------|----------|----------|
| FAISS index build (48K jobs) | ~45-60 min | ~15 min |
| Single assessment + RAG | ~10-15s | ~3-5s |
| Model load (first run) | ~19s | ~14s |

## 🔧 Troubleshooting

### PyTorch DLL Loading Error (Windows)
```bash
# Reinstall CPU-only PyTorch
pip uninstall torch -y
pip install torch --index-url https://download.pytorch.org/whl/cpu

# Or install with CUDA 12.8 for RTX 50-series
pip install torch --index-url https://download.pytorch.org/whl/cu128
```

### Missing FAISS Indexes
```bash
# Check if indexes exist
dir data\generated\*.faiss

# If missing, build them
python scripts/build_rag_indexes.py
```

### Module Not Found Errors
```bash
# Ensure you're using Python 3.12 with dependencies
C:\Users\phuct\AppData\Local\Programs\Python\Python312\python.exe -c "import torch; print('OK')"
```

## Architecture Contracts

- [O*NET Ingestion Contract](docs/architecture/onet-ingestion-contract.md) — how Excel files become YAML artifacts
- [Work-Style to Big Five Mapping](docs/architecture/workstyle-to-big5-contract.md) — 21 work styles → OCEAN mapping
- [Occupation Scoring Contract](docs/architecture/occupation-scoring-contract.md) — scoring formula and fallback policy
- [Occupation-First ADR](docs/decisions/adr-occupation-first-deterministic-v1.md) — why occupation-first

## What is explicitly deferred

- Major mapping or university-program mapping in the primary runtime path
- Agentic AI in the critical path
- Free-form LLM psychometric scoring
- RAG-driven reranking before the deterministic occupation engine is stable
- CV parsing

## Environment

| Variable | Purpose |
|---|---|
| `AWS_REGION` | Optional AWS integrations |
| `BEDROCK_MODEL_ID` | Later-phase explanation experiments |
| `USE_BEDROCK_EXPLANATIONS` | Set to `1` to enable Bedrock narrative generation |
| `ENABLE_UI` | Set to `1` (default) to enable assessment UI |
| `DEFAULT_ASSESSMENT_MODE` | `demo` (default) or `extended` |
| `TOP_K` | Number of top occupations to show (default: 10) |

## Source-of-truth docs

- `docs/decisions/adr-occupation-first-deterministic-v1.md`
- `docs/architecture/occupation-scoring-contract.md`
