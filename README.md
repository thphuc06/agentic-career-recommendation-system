# Career DNA Vietnam - AI Career Guidance Platform

An occupation-first, deterministic career recommendation system enhanced with RAG (Retrieval-Augmented Generation) for explainable, localized career guidance tailored to the Vietnamese job market.

## 🎯 What It Does

1. **Assessment**: Users complete RIASEC + Big Five + EQ assessments
2. **Deterministic Scoring**: Pearson correlation (RIASEC) + Euclidean similarity (Big Five) ranks occupations
3. **RAG Enhancement**: Semantic retrieval adds explainable narratives, Vietnam market context, and skill recommendations
4. **Output**: Top-K occupations with scores + "Why this fits you" explanations

## 📊 Features

### Core Assessment
- **RIASEC + Big Five + EQ assessments** with deterministic scoring
- **Pearson correlation** for RIASEC interest matching
- **Euclidean similarity** for Big Five work-style fit
- **Generated O*NET artifacts** from raw Excel sources (`data/generated/`):
  - `occupation_catalog.yaml` — from `Occupation Data.xlsx`
  - `occupation_interest_profiles.yaml` — from `Interests.xlsx` (OI scale, RIASEC)
  - `occupation_workstyles_raw.yaml` — from `Work Styles.xlsx` (WI scale)
  - `occupation_workfit_profiles.yaml` — Big Five derived from work-style mapping
  - `assessment_riasec_30.yaml` — O*NET Interest Profiler 30-item form
  - `assessment_big5_20.yaml` — IPIP Mini-IPIP 20-item form
- **Versioned assessment fixtures** for `RIASEC`, `Big Five`, and `EQ-style SJT` under `data/fixtures/`
- **Occupation-first ranking** keyed by `onet_soc_code`
- **Explicit `interest_fit`, `work_fit`, `market_fit`, and version metadata** in the output contract

### RAG Enhancement Layer (NEW)
- **Semantic retrieval** using neural embeddings (`AITeamVN/Vietnamese_Embedding`, 1024-dim)
  - Optimized for Vietnamese + English text matching
  - 0.818 MRR@10 on Vietnamese retrieval benchmarks
- **Vietnam market context** from 48K real job postings (VietJobs dataset):
  - Job demand counts, salary ranges, top locations
  - Technical + soft skills in demand
  - Experience requirement distribution
- **Career guidance** from 1,785 Q&A pairs:
  - Skills needed, career paths, expert advice
- **Vietnamese narrative generation** (template-based, deterministic, no LLM costs):
  - "Tại sao nghề này phù hợp với bạn"
  - Market context, required skills, career roadmap
  - Collapsible UI section per occupation
- **Optional RAG**: Pipeline works with or without indexes present
- **FAISS-based local retrieval**: No database server needed, just files on disk

### UI & CLI
- **Local FastAPI app** with assessment UI at `http://127.0.0.1:8000`
- **Minimal assessment UI**: render questions, submit, show top-K occupations with narratives
- **Rich Vietnamese narratives** with market stats, skills, and career guidance
- **Language toggle**: Vietnamese / English UI
- **Resource bootstrap scripts** for fixture and metadata preparation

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

```bash
python -m venv .venv
.venv\Scripts\activate

# Install base dependencies
pip install -e .[dev]

# Install RAG dependencies (for semantic retrieval + narratives)
pip install torch --index-url https://download.pytorch.org/whl/cu128
pip install sentence-transformers faiss-cpu

# Generate O*NET artifacts from Excel sources
python scripts/generate_onet_artifacts.py

# Download RAG datasets (first time only)
python scripts/download_rag_datasets.py

# Build FAISS indexes (first time only, requires GPU or patience)
python scripts/build_rag_indexes.py

# Run deterministic demo
career-dna-poc demo

# Start the server (includes UI at http://127.0.0.1:8000)
career-dna-poc serve --reload

# Run tests
pytest
```

### Quick start (without venv, using existing Python 3.12)

```cmd
:: All dependencies already installed in Python 3.12
set PYTHONPATH=C:\HCMUS\OMX\career-dna-vietnam-platform\src

:: Start server
python -m career_dna_poc.cli serve --reload

:: Or run demo
python -m career_dna_poc.cli demo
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
