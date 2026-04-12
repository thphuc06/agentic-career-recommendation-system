# Career DNA Vietnam - AI Career Guidance Platform

An occupation-first, deterministic career recommendation system enhanced with RAG (Retrieval-Augmented Generation) for explainable, localized career guidance tailored to the Vietnamese job market.

## 🎯 What It Does

1. **Assessment**: Users complete RIASEC + Big Five + EQ assessments
2. **Deterministic Scoring**: Pearson correlation (RIASEC) + Euclidean similarity (Big Five) ranks occupations
3. **RAG Enhancement**: Semantic retrieval adds explainable narratives, Vietnam market context, and skill recommendations
4. **Output**: Top-K occupations with scores + "Why this fits you" explanations

## 📊 Features

- **Generated O*NET artifacts** from raw Excel sources (`data/generated/`):
  - `occupation_catalog.yaml` — from `Occupation Data.xlsx`
  - `occupation_interest_profiles.yaml` — from `Interests.xlsx` (OI scale, RIASEC)
  - `occupation_workstyles_raw.yaml` — from `Work Styles.xlsx` (WI scale)
  - `occupation_workfit_profiles.yaml` — Big Five derived from work-style mapping
  - `assessment_riasec_30.yaml` — O*NET Interest Profiler 30-item form
  - `assessment_big5_20.yaml` — IPIP Mini-IPIP 20-item form
- **Versioned assessment fixtures** for `RIASEC`, `Big Five`, and `EQ-style SJT` under `data/fixtures/`
- **Deterministic scoring and normalization** (Pearson for interests, Euclidean for work-fit)
- **Occupation-first ranking** keyed by `onet_soc_code`
- **Explicit `interest_fit`, `work_fit`, `market_fit`, and version metadata** in the output contract
- **RAG enhancement layer** with semantic retrieval from:
  - VietJobs dataset (48K Vietnamese job postings)
  - Career Guidance dataset (1,785 Q&A pairs)
- **Local FastAPI app and CLI** for testing the deterministic path
- **Minimal assessment UI** (render questions, submit, show top-K occupations with narratives)
- **Resource bootstrap scripts** for fixture and metadata preparation

## Generated Artifacts

The offline transformation pipeline (`scripts/generate_onet_artifacts.py`) reads the 3 O*NET Excel source files and produces versioned YAML artifacts:

```bash
python scripts/generate_onet_artifacts.py
```

Runtime **prefers generated artifacts** over hand-authored fixtures. If generated files are missing, it falls back to `data/fixtures/`.

> **Note:** The Excel source files (`*.xlsx`) are gitignored to keep the repo small. The generated YAML artifacts in `data/generated/` contain all the data needed to run the system.

## RAG Enhancement Layer

The system now includes a RAG (Retrieval-Augmented Generation) layer that enhances deterministic recommendations with explainable narratives and Vietnam market context:

### Datasets

| Dataset | Source | Size | Purpose |
|---------|--------|------|---------|
| VietJobs | HuggingFace (`dinhieufam/VietJobs`) | 48,092 jobs | Vietnam market context (salary, demand, skills) |
| Career Guidance | HuggingFace (`VamshiSurya/Career-Guidance`) | 1,785 Q&As | Career advice, skills needed, career paths |

### How RAG Works

1. **Deterministic scoring** ranks occupations by RIASEC + Big Five fit (existing pipeline)
2. **Semantic retrieval** searches VietJobs and Career Guidance datasets for each top-K occupation
3. **Aggregation** computes job counts, salary ranges, top locations, and required skills
4. **Narrative generation** creates Vietnamese explanations ("Why this fits you")
5. **Enhanced output** includes scores + narratives + market context

### Building FAISS Indexes

The RAG layer requires FAISS vector indexes for semantic search. These are NOT committed to the repo due to size. Build them with:

```bash
# Option 1: Local build (requires sentence-transformers)
pip install -e .[rag]
python scripts/build_rag_indexes.py

# Option 2: Google Colab (recommended for Windows)
# Use scripts/colab_build_indexes.ipynb on Colab with GPU
# Download the 4 generated files to data/generated/
```

See `RAG_IMPLEMENTATION_PLAN.md` and `AGENT_HANDOFF_RAG.md` for detailed implementation notes.

## Quick start

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e .[dev]

# Generate O*NET artifacts from Excel sources
python scripts/generate_onet_artifacts.py

# Run deterministic demo
career-dna-poc demo

# Start the server (includes UI at http://127.0.0.1:8000)
career-dna-poc serve --reload

# Run tests
pytest
```

## Useful commands

```bash
# Score a submission file
career-dna-poc score data/fixtures/sample_user_responses.json

# Get recommendations with full pipeline output
career-dna-poc recommend data/fixtures/sample_user_responses.json

# Bootstrap external resource metadata
career-dna-poc bootstrap-resources --metadata-only

# Regenerate O*NET artifacts
python scripts/generate_onet_artifacts.py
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
