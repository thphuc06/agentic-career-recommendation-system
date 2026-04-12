# 🤖 Agent Instructions - RAG Implementation

**Agent:** Read this entire document before starting. It contains your complete context and task list.

## 📋 Your Mission

Continue implementing the RAG (Retrieval-Augmented Generation) enhancement layer for the Career DNA Vietnam project. The deterministic scoring pipeline is complete and working. Your job is to add semantic retrieval, narrative generation, and UI enhancement.

## 🔍 Step 1: Explore the Codebase (DO THIS FIRST)

Before making any changes, read these files to understand the project:

### Essential Reading (read in this order):
1. **`README.md`** - Project overview and quick start
2. **`src/career_dna_poc/pipeline.py`** - Current deterministic pipeline
3. **`src/career_dna_poc/scoring.py`** - How scoring works (Pearson + Euclidean)
4. **`src/career_dna_poc/schemas.py`** - Data models (you'll add fields here)
5. **`src/career_dna_poc/service.py`** - FastAPI app and UI endpoints
6. **`src/career_dna_poc/templates/results.html`** - Results page (you'll enhance this)
7. **`src/career_dna_poc/rag/__init__.py`** - RAG module structure (partially created)
8. **`src/career_dna_poc/rag/embedder.py`** - TF-IDF embedder (fallback, needs upgrade)

### Key Data Files:
- **`data/generated/occupation_catalog.yaml`** - O*NET occupations
- **`data/generated/occupation_interest_profiles.yaml`** - RIASEC profiles per occupation
- **`data/fixtures/assessment_definitions.yaml`** - Assessment items
- **`data/external/vietjobs_raw.parquet`** - 48K Vietnamese jobs (downloaded, ready for indexing)
- **`data/external/career_guidance_qa.json`** - 1,785 career Q&As (downloaded, ready for indexing)

### Architecture Docs:
- **`docs/architecture/occupation-scoring-contract.md`** - Scoring contract (DON'T break this)
- **`docs/architecture/workstyle-to-big5-contract.md`** - Work style mapping

## ✅ Step 2: Check Current Progress

Run these commands to see what's already done:

```bash
# Check if datasets are downloaded
ls data/external/vietjobs_raw.parquet
ls data/external/career_guidance_qa.json

# Check if FAISS indexes exist (they probably DON'T yet)
ls data/generated/*.faiss

# Check if RAG module exists
ls src/career_dna_poc/rag/

# Run the deterministic pipeline (should work)
career-dna-poc demo
```

## 🚧 Step 3: Identify the Blocker

The **critical issue** is: **PyTorch/ONNX DLL loading failure on Windows + Anaconda**.

Check if it's been fixed:
```bash
python -c "import torch; print('PyTorch OK!')"
python -c "import onnxruntime; print('ONNX OK!')"
python -c "from sentence_transformers import SentenceTransformer; print('All OK!')"
```

**If these work:** Great! Continue with neural embeddings.  
**If these fail:** Use one of the solutions below.

## 🔧 Step 4: Resolve the Blocker (Choose One Path)

### Path A: Fix DLL Issue (Preferred)
See the "Critical Problem: PyTorch/ONNX DLL Loading Failure" section below for solutions.

### Path B: Use Google Colab for Index Building
1. Open `scripts/colab_build_indexes.ipynb` in Google Colab
2. Upload the 2 dataset files from `data/external/`
3. Run all cells (5-10 min)
4. Download the 4 generated `.faiss` and `.json` files
5. Place them in `data/generated/`
6. Continue with Phase 3-7

### Path C: Use TF-IDF Fallback (Lower Quality)
If you can't fix the DLL issue and don't want to use Colab:
```bash
# TF-IDF already implemented, just run:
python scripts/build_rag_indexes.py
```
Note: This works but has ~70% accuracy vs ~90% for neural embeddings.

## 📋 Step 5: Continue Implementation

After unblocking Phase 2, follow the TODO list in this document:
- Phase 3: Semantic Retrieval & Aggregation
- Phase 4: Narrative Generation
- Phase 5: Pipeline Integration
- Phase 6: UI Enhancement
- Phase 7: Testing

See the "Complete Implementation Plan" section below for detailed tasks.

## ⚠️ Important Constraints

1. **DO NOT modify deterministic scoring** - RAG only adds context, doesn't change scores
2. **Keep RAG optional** - Pipeline should work even if RAG is disabled
3. **Handle missing data gracefully** - If semantic search fails, use empty context
4. **Vietnamese language** - Narratives must be in Vietnamese
5. **No LLM costs** - Use template-based narratives, not GPT/Claude calls
6. **Test before committing** - Run `pytest` after each phase

## 📊 Step 6: Report Progress

After completing work, update this file:
- Check off completed tasks in the TODO list
- Note any issues encountered
- Update the status summary

---

# 🚧 RAG Implementation - Agent Handoff Document

**Project:** Career DNA Vietnam - RAG-Enhanced Career Recommendations  
**Created:** April 12, 2026  
**Status:** Phase 1 Complete, Phase 2 Blocked  
**Last Updated:** 2026-04-12

---

## 📊 Current Status

### ✅ COMPLETED

- [x] **Datasets Downloaded** (Phase 1)
  - [x] VietJobs: 48,092 Vietnamese job postings from `dinhieufam/VietJobs`
  - [x] Career Guidance: 1,785 Q&A pairs from `VamshiSurya/Career-Guidance`
  - [x] Files saved to `data/external/`
  - [x] Data quality validated

### ⏸️ BLOCKED (Need Resolution)

- [ ] **FAISS Index Building** (Phase 2)
  - [ ] VietJobs FAISS index (`data/generated/vietjobs_index.faiss`)
  - [ ] VietJobs metadata (`data/generated/vietjobs_metadata.json`)
  - [ ] Career Guidance FAISS index (`data/generated/career_guidance_index.faiss`)
  - [ ] Career Guidance metadata (`data/generated/career_guidance_metadata.json`)
  - [ ] TF-IDF vectorizer (fallback option: `data/generated/tfidf_vectorizer.json`)

### ⬜ NOT STARTED

- [ ] **Semantic Retrieval & Aggregation** (Phase 3)
- [ ] **Narrative Generation** (Phase 4)
- [ ] **Pipeline Integration** (Phase 5)
- [ ] **UI Enhancement** (Phase 6)
- [ ] **End-to-End Testing** (Phase 7)

---

## 🐛 Critical Problem: PyTorch/ONNX DLL Loading Failure

### Error Message
```
OSError: [WinError 1114] A dynamic link library (DLL) initialization routine failed.
Error loading "c10.dll" or one of its dependencies.
```

Also affects:
- `onnxruntime` (same DLL loading issue)
- `fastembed` (depends on onnxruntime)
- `sentence-transformers` (depends on torch)

### Root Cause
Windows + Anaconda Python environment has conflicting C++ runtime libraries. PyTorch and ONNX Runtime cannot load their native DLL dependencies.

### What DOES Work
- ✅ `scikit-learn` (TF-IDF, no DLL issues)
- ✅ `pandas` (data loading)
- ✅ `faiss-cpu` (index operations, not model loading)
- ✅ `httpx`, `requests` (HTTP libraries)
- ✅ Base Python operations

### What DOESN'T Work
- ❌ `torch` (PyTorch)
- ❌ `onnxruntime`
- ❌ `sentence-transformers`
- ❌ `fastembed`
- ❌ Any library that depends on the above

---

## 🔧 Solutions to Try (Choose One)

### Solution 1: Fix PyTorch/ONNX DLL Issue (Preferred)

**Try these in order:**

1. **Install Visual Studio Build Tools**
   ```
   Download: https://visualstudio.microsoft.com/visual-cpp-build-tools/
   Select: "Desktop development with C++" workload
   Install → Restart PC → Retry
   ```

2. **Reinstall PyTorch CPU-only version**
   ```bash
   pip uninstall torch torchvision torchaudio -y
   pip install torch --index-url https://download.pytorch.org/whl/cpu
   python -c "import torch; print('PyTorch OK!')"
   ```

3. **Use GPU PyTorch** (if you have CUDA-capable GPU)
   ```bash
   pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
   python -c "import torch; print('CUDA available:', torch.cuda.is_available())"
   ```

4. **Use standard Python** (not Anaconda)
   ```
   Download from: https://www.python.org/downloads/
   Create fresh venv
   pip install -e .[dev,rag]
   ```

### Solution 2: Use Google Colab for Index Building

If you can't fix the DLL issue locally:

1. Create a Google Colab notebook (code provided below)
2. Run it on Colab's free T4 GPU (or even CPU)
3. Download the 4 generated files
4. Place them in `data/generated/` on your PC
5. Continue with remaining phases

**Colab Notebook Code:** (see `scripts/colab_build_indexes.ipynb` template)

### Solution 3: Use TF-IDF (Fallback, Less Accurate)

TF-IDF works on this system. It's keyword-based matching (not semantic embeddings).

**Pros:**
- ✅ Works immediately
- ✅ Fast
- ✅ No DLL issues

**Cons:**
- ⚠️ Only matches keywords, not semantics
- ⚠️ Vietnamese ↔ English translation won't work
- ⚠️ Accuracy: ~70% vs neural embeddings ~90%

**To use TF-IDF:**
```bash
cd C:\HCMUS\CAREER_PROJECT\agentic-career-recommendation-system
python scripts/build_rag_indexes.py
```

---

## 🎯 Recommended Embedding Model (Once DLL Issue is Fixed)

### Best Choice: `intfloat/multilingual-e5-large`

- **Dimension:** 1024
- **Languages:** Vietnamese + English (100+ languages)
- **Quality:** ⭐⭐⭐⭐⭐ (Best for this use case)
- **VRAM Needed:** ~2GB (your 8GB is more than enough)
- **CPU RAM Needed:** ~4GB (your 32GB is more than enough)

### Why This Model?
- Trained on 100+ languages including Vietnamese
- Same model family as what's already in your `resource_manifest.yaml`
- Excellent for job title/description semantic matching
- Supports both passage and query embeddings

### Alternative: `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`
- Smaller, faster (~500MB)
- Good quality for EN+VI
- Use if you want faster inference with slightly less accuracy

---

## 📋 Complete Implementation Plan

### Phase 1: Dataset Download ✅ COMPLETE
**Status:** Done  
**Files Created:**
- `scripts/download_rag_datasets.py`
- `data/external/vietjobs_raw.parquet` (48K jobs)
- `data/external/career_guidance_qa.json` (1,785 Q&As)

### Phase 2: FAISS Index Building ⏸️ BLOCKED
**Status:** Blocked by DLL issue  
**Files to Create:**
- `scripts/build_rag_indexes.py` (already created, just can't run)
- `src/career_dna_poc/rag/embedder.py` (TF-IDF version created, needs neural version)
- `data/generated/vietjobs_index.faiss`
- `data/generated/vietjobs_metadata.json`
- `data/generated/career_guidance_index.faiss`
- `data/generated/career_guidance_metadata.json`

**What Needs to Happen:**
1. Fix PyTorch/ONNX DLL issue OR use Colab
2. Run: `python scripts/build_rag_indexes.py`
3. Verify indexes work with test queries

### Phase 3: Semantic Retrieval & Aggregation ⬜ NOT STARTED
**Status:** Waiting for Phase 2  
**Files to Create:**
- `src/career_dna_poc/rag/retriever.py` - Semantic search wrapper
- `src/career_dna_poc/rag/aggregator.py` - Aggregate VietJobs results
- `src/career_dna_poc/rag/context_builder.py` - Build occupation context

**What It Does:**
- For each O*NET occupation (e.g., "Software Developer")
- Semantic search VietJobs index → get matching Vietnamese jobs
- Aggregate: job count, avg salary, top locations, top skills
- Semantic search Career Guidance index → get relevant Q&As
- Return structured context object

### Phase 4: Narrative Generation ⬜ NOT STARTED
**Status:** Waiting for Phase 3  
**Files to Create:**
- `src/career_dna_poc/rag/narrative_generator.py` - Template-based narratives
- `src/career_dna_poc/rag/templates_vi.py` - Vietnamese narrative templates

**What It Does:**
- Takes user profile + occupation + retrieved context
- Generates Vietnamese explanation narrative
- Sections: "Why it fits", "Skills needed", "Market context", "Career path"
- Template-based (deterministic, no LLM needed)

### Phase 5: Pipeline Integration ⬜ NOT STARTED
**Status:** Waiting for Phase 4  
**Files to Modify:**
- `src/career_dna_poc/rag/enhancer.py` - RAG enhancement wrapper
- `src/career_dna_poc/pipeline.py` - Add RAG step
- `src/career_dna_poc/schemas.py` - Add narrative fields
- `src/career_dna_poc/fixtures.py` - Add RAG resource loaders

**What It Does:**
- Integrates RAG into existing deterministic pipeline
- After ranking occupations, enrich each with narrative + context
- Doesn't modify scores (only adds context)

### Phase 6: UI Enhancement ⬜ NOT STARTED
**Status:** Waiting for Phase 5  
**Files to Modify:**
- `src/career_dna_poc/templates/results.html` - Show narratives
- `src/career_dna_poc/service.py` - Pass RAG data to UI

**What It Does:**
- Displays "Why this occupation fits you"
- Shows market context (salary, demand, location)
- Lists required skills
- Vietnamese language UI

### Phase 7: Testing ⬜ NOT STARTED
**Status:** Waiting for Phase 6  
**Files to Create:**
- `tests/test_rag_*.py` - Unit tests
- `test_rag_e2e.py` - End-to-end test

---

## 🏗️ Architecture Overview

```
User Assessment (RIASEC + Big Five + EQ)
    ↓
Deterministic Scoring (Pearson + Euclidean)
    ↓
Top-K O*NET Occupations
    ↓
┌─────────────────────────────────────────┐
│ RAG ENHANCEMENT LAYER (To Implement)    │
│                                          │
│ For EACH occupation:                     │
│ 1. Semantic search VietJobs index        │
│    → Get matching Vietnamese jobs        │
│ 2. Aggregate results                     │
│    → job_count, salary, location, skills │
│ 3. Semantic search Career Guidance       │
│    → Get relevant Q&As                   │
│ 4. Generate narrative (Vietnamese)       │
│    → "Why it fits" explanation           │
│ 5. Add context to candidate              │
└─────────────────────────────────────────┘
    ↓
Enhanced Recommendation with Narrative
```

---

## 💻 Your Hardware (More Than Enough)

- **GPU:** 8GB VRAM → Can run multilingual-e5-large easily (~2GB needed)
- **CPU:** i5-14600KF → Excellent for batch processing
- **RAM:** 32GB → Plenty for 50K embeddings
- **Storage:** Plenty of space for indexes (~100MB total)

**The issue is purely a software/DLL configuration problem, NOT hardware limitations.**

---

## 🚀 Next Steps for Agent

### Immediate Priority (Choose One Path):

**Path A: Fix DLL Issue (Preferred)**
1. Try the solutions listed above
2. Test: `python -c "import torch; print('OK')"`
3. If OK, run: `python scripts/build_rag_indexes.py`
4. Continue with Phase 3-7

**Path B: Use Colab**
1. Use the Colab notebook code below
2. Download 4 files to `data/generated/`
3. Continue with Phase 3-7

**Path C: Use TF-IDF Fallback**
1. Run: `python scripts/build_rag_indexes.py` (already configured for TF-IDF)
2. Continue with Phase 3-7
3. Later upgrade to neural embeddings

### After Phase 2 is Unblocked:

1. Implement Phase 3: Semantic retrieval and aggregation
2. Implement Phase 4: Narrative generation
3. Implement Phase 5: Pipeline integration
4. Implement Phase 6: UI enhancement
5. Run tests and validate

---

## 📚 Reference Files Already Created

### Scripts:
- `scripts/download_rag_datasets.py` ✅ Working
- `scripts/build_rag_indexes.py` ✅ Created (can't run due to DLL issue)

### RAG Module Structure:
- `src/career_dna_poc/rag/__init__.py` ✅ Created
- `src/career_dna_poc/rag/embedder.py` ✅ Created (TF-IDF version)

### External Data:
- `data/external/vietjobs_raw.parquet` ✅ 48K rows
- `data/external/career_guidance_qa.json` ✅ 1,785 Q&As
- `data/external/vietjobs_sample.json` ✅ Sample for inspection

### Documentation:
- `RAG_IMPLEMENTATION_PLAN.md` ✅ Full implementation plan
- `NEXT_STEPS_ANALYSIS.md` ✅ Analysis and recommendations

---

## 🧪 Testing Plan (For Later)

Once all phases are implemented:

```bash
# Test VietJobs retrieval
python -c "
from career_dna_poc.rag.retriever import SemanticRetriever
retriever = SemanticRetriever.load('data/generated')
results = retriever.search_vietjobs('Software Developer', top_k=5)
print(f'Found {len(results)} matches')
"

# Test Career Guidance retrieval
python -c "
from career_dna_poc.rag.retriever import SemanticRetriever
retriever = SemanticRetriever.load('data/generated')
results = retriever.search_guidance('skills for software developer', top_k=3)
print(f'Found {len(results)} Q&As')
"

# Test full pipeline
python -m career_dna_poc score data/fixtures/sample_user_responses.json

# Test UI
uvicorn career_dna_poc.service:app --reload
```

---

## 💡 Important Notes

1. **RAG does NOT modify scores** - Only adds context to recommendations
2. **Semantic mapping is approximate** - Expect 70-85% accuracy with neural embeddings
3. **Vietnamese + English matching** - The multilingual-e5-large model handles both
4. **FAISS is file-based** - No database server needed, just files on disk
5. **Template-based narratives** - Deterministic, no LLM costs, auditable

---

## 📞 Contact/Context

This implementation is part of the Career DNA Vietnam project - a Vietnam-first AI career guidance platform. The RAG layer enhances deterministic occupation recommendations with:
- Explainable narratives ("Why this occupation fits you")
- Vietnam market context (salary, demand, skills)
- Career guidance content (skills needed, career paths)

The deterministic scoring pipeline (Pearson for RIASEC, Euclidean for Big Five) remains the core truth. RAG only adds context, it doesn't modify ranking.

---

## ✅ Checklist Summary

```
Phase 1: Dataset Download                    ✅ COMPLETE
  ├─ VietJobs (48K jobs)                     ✅ Done
  └─ Career Guidance (1,785 Q&As)            ✅ Done

Phase 2: FAISS Index Building                ⏸️ BLOCKED (DLL issue)
  ├─ VietJobs index                          ⏸️ Pending
  ├─ VietJobs metadata                       ⏸️ Pending
  ├─ Career Guidance index                   ⏸️ Pending
  └─ Career Guidance metadata                ⏸️ Pending

Phase 3: Semantic Retrieval                  ⬜ NOT STARTED
Phase 4: Narrative Generation                ⬜ NOT STARTED
Phase 5: Pipeline Integration                ⬜ NOT STARTED
Phase 6: UI Enhancement                      ⬜ NOT STARTED
Phase 7: Testing                             ⬜ NOT STARTED
```

**Next action required:** Fix PyTorch/ONNX DLL issue OR use Colab to build indexes, then continue with Phase 3.
