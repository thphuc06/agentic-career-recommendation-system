# 📋 RAG Implementation TODO List

**Project:** Career DNA Vietnam - RAG-Enhanced Career Recommendations  
**Created:** April 12, 2026  
**Status:** Phase 1 Complete, Phase 2 Blocked

---

## Phase 1: Dataset Download ✅ COMPLETE

- [x] Download VietJobs dataset (48,092 Vietnamese job postings)
- [x] Download Career Guidance dataset (1,785 Q&A pairs)
- [x] Save to `data/external/`
- [x] Validate data quality
- [x] Create download script (`scripts/download_rag_datasets.py`)

**Files Created:**
- ✅ `data/external/vietjobs_raw.parquet` (48K jobs)
- ✅ `data/external/career_guidance_qa.json` (1,785 Q&As)
- ✅ `data/external/vietjobs_sample.json` (sample for inspection)
- ✅ `scripts/download_rag_datasets.py` (reusable)

---

## Phase 2: FAISS Index Building ⏸️ BLOCKED

**Status:** Waiting for PyTorch/ONNX DLL issue resolution

- [ ] Fix PyTorch/ONNX DLL loading issue **OR** use Colab
- [ ] Build VietJobs FAISS index
- [ ] Build Career Guidance FAISS index
- [ ] Save metadata files
- [ ] Test semantic search quality

**Files Needed:**
- ⏸️ `data/generated/vietjobs_index.faiss` (~50MB)
- ⏸️ `data/generated/vietjobs_metadata.json` (~5MB)
- ⏸️ `data/generated/career_guidance_index.faiss` (~10MB)
- ⏸️ `data/generated/career_guidance_metadata.json` (~2MB)

**Files Already Created:**
- ✅ `scripts/build_rag_indexes.py` (ready to run once DLL issue fixed)
- ✅ `src/career_dna_poc/rag/embedder.py` (TF-IDF version, can be upgraded)
- ✅ `scripts/colab_build_indexes.ipynb` (Colab alternative)

**How to Unblock:**

**Option A: Fix DLL Issue** (15-30 min)
```bash
# 1. Install Visual Studio Build Tools
# Download: https://visualstudio.microsoft.com/visual-cpp-build-tools/
# Select: "Desktop development with C++"

# 2. Reinstall PyTorch
pip uninstall torch -y
pip install torch --index-url https://download.pytorch.org/whl/cpu

# 3. Test
python -c "import torch; print('PyTorch OK!')"

# 4. If OK, run:
python scripts/build_rag_indexes.py
```

**Option B: Use Google Colab** (10 min)
1. Open `scripts/colab_build_indexes.ipynb` in Colab
2. Upload your 2 dataset files
3. Run all cells
4. Download 4 generated files
5. Place in `data/generated/`

---

## Phase 3: Semantic Retrieval & Aggregation ⬜ NOT STARTED

**Status:** Waiting for Phase 2 completion

- [ ] Create `SemanticRetriever` class
- [ ] Implement VietJobs semantic search
- [ ] Implement Career Guidance semantic search
- [ ] Create market data aggregator
- [ ] Create context builder
- [ ] Test retrieval quality

**Files to Create:**
- `src/career_dna_poc/rag/retriever.py`
- `src/career_dna_poc/rag/aggregator.py`
- `src/career_dna_poc/rag/context_builder.py`

---

## Phase 4: Narrative Generation ⬜ NOT STARTED

**Status:** Waiting for Phase 3 completion

- [ ] Create `NarrativeGenerator` class
- [ ] Write Vietnamese narrative templates
- [ ] Implement "Why it fits" section
- [ ] Implement "Skills needed" section
- [ ] Implement "Market context" section
- [ ] Handle missing data gracefully
- [ ] Test narrative quality

**Files to Create:**
- `src/career_dna_poc/rag/narrative_generator.py`
- `src/career_dna_poc/rag/templates_vi.py`

---

## Phase 5: Pipeline Integration ⬜ NOT STARTED

**Status:** Waiting for Phase 4 completion

- [ ] Create `RAGEnhancer` class
- [ ] Update `pipeline.py` to include RAG step
- [ ] Update `schemas.py` with new fields
- [ ] Add narrative, market_context, skills_required fields
- [ ] Test full pipeline end-to-end

**Files to Create/Modify:**
- `src/career_dna_poc/rag/enhancer.py` (new)
- `src/career_dna_poc/pipeline.py` (modify)
- `src/career_dna_poc/schemas.py` (modify)
- `src/career_dna_poc/fixtures.py` (modify)

---

## Phase 6: UI Enhancement ⬜ NOT STARTED

**Status:** Waiting for Phase 5 completion

- [ ] Update results template to show narratives
- [ ] Add "Why this fits you" section
- [ ] Add market context display
- [ ] Add skills required list
- [ ] Test UI end-to-end

**Files to Modify:**
- `src/career_dna_poc/templates/results.html`
- `src/career_dna_poc/service.py`

---

## Phase 7: Testing ⬜ NOT STARTED

**Status:** Waiting for Phase 6 completion

- [ ] Write unit tests for retriever
- [ ] Write unit tests for narrative generator
- [ ] Write integration tests for pipeline
- [ ] Write E2E test for UI
- [ ] Test semantic search quality
- [ ] Test narrative quality
- [ ] Performance testing

**Files to Create:**
- `tests/test_rag_retriever.py`
- `tests/test_rag_narrative_generator.py`
- `tests/test_rag_enhancer.py`
- `test_rag_e2e.py`

---

## Summary Progress

```
Phase 1: Dataset Download                    ✅ 100% (4/4 tasks)
Phase 2: FAISS Index Building                ⏸️ 0% (0/4 tasks) - BLOCKED
Phase 3: Semantic Retrieval                  ⬜ 0% (0/6 tasks)
Phase 4: Narrative Generation                ⬜ 0% (0/7 tasks)
Phase 5: Pipeline Integration                ⬜ 0% (0/5 tasks)
Phase 6: UI Enhancement                      ⬜ 0% (0/5 tasks)
Phase 7: Testing                             ⬜ 0% (0/7 tasks)

Overall Progress: 4/42 tasks complete (~10%)
Critical Path: Phase 2 must be unblocked before continuing
```

---

## Next Immediate Action

**UNBLOCK PHASE 2** by choosing one:

1. **Fix DLL issue** → Run `scripts/build_rag_indexes.py`
2. **Use Colab** → Run `scripts/colab_build_indexes.ipynb`, download 4 files
3. **Use TF-IDF fallback** → Run `scripts/build_rag_indexes.py` (already configured)

**Once Phase 2 is complete, I'll immediately implement Phases 3-7.**

---

## Key Decisions Made

| Decision | Rationale |
|----------|-----------|
| Semantic mapping only | No manual O*NET ↔ VietJobs mapping |
| FAISS for vectors | File-based, no database server |
| Template-based narratives | Deterministic, free, auditable |
| multilingual-e5-large | Best quality for Vietnamese + English |
| RAG doesn't modify scores | Only adds context, keeps deterministic core |

---

## Reference Documents

- `AGENT_HANDOFF_RAG.md` - Detailed handoff with problem analysis
- `RAG_IMPLEMENTATION_PLAN.md` - Full implementation plan
- `scripts/colab_build_indexes.ipynb` - Colab notebook for Phase 2
- `scripts/build_rag_indexes.py` - Local build script (needs DLL fix)
