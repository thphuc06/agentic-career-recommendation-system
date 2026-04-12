# Next-Step Implementation Analysis & Recommendations

**Date:** April 12, 2026  
**Project:** Career DNA Vietnam - Agentic Career Recommendation System  
**Current State:** Deterministic MVP (Occupation-First v1)  
**RAG Plan:** See `RAG_IMPLEMENTATION_PLAN.md` for detailed 6-phase implementation

---

## 📊 CURRENT STATE SUMMARY

*(See RAG_IMPLEMENTATION_PLAN.md for full details)*

### ✅ What's Already Implemented

1. **Assessment Battery:**
   - ✅ RIASEC: 30-item O*NET Interest Profiler (official items, Vietnamese translated)
   - ✅ Big Five: 20-item Mini-IPIP (official items, Vietnamese translated)
   - ✅ EQ-style SJT: 4-item situational judgment test (demo scaffold)
   - All assessments stored in `data/generated/` and `data/fixtures/assessment_definitions.yaml`

2. **Deterministic Scoring Pipeline:**
   - ✅ Pearson correlation for RIASEC interest fit (`interest_fit`)
   - ✅ Euclidean similarity for Big Five + EQ work fit (`work_fit`)
   - ✅ Market evidence integration (`market_fit`)
   - ✅ Formula: `overall_score = (interest_fit * 0.60) + (work_fit * 0.20) + (market_fit * 0.20)`

3. **Occupation Data:**
   - ✅ O*NET occupation catalog (from Excel sources)
   - ✅ RIASEC profiles per occupation
   - ✅ Work-style profiles (21 O*NET Work Styles → Big Five mapping)
   - ✅ Market evidence fixtures (Vietnam-focused, but limited)

4. **Tech Stack:**
   - ✅ FastAPI backend (Python)
   - ✅ Pydantic schemas for all data contracts
   - ✅ Jinja2 UI templates (assessment + results pages)
   - ✅ HuggingFace integration scaffold (`bootstrap_resources.py`)
   - ✅ YAML-based fixture/Artifact system

5. **Architecture Contracts:**
   - ✅ Work-Style → Big Five mapping contract (21 work styles → OCEAN)
   - ✅ Occupation scoring contract (Pearson + Euclidean + market signals)
   - ✅ Deterministic-first ADR (agentic AI NOT in critical path)

---

## 🔍 ISSUE ANALYSIS: Big Five ↔ RIASEC Bridge

### Your Concern:
> *"BIG5 score that we want to make a bridge for connect with RIASEC work styles it not precise, or just demo"*

### Current State:
**This is CORRECT - the bridge is currently a heuristic demo, not scientifically validated.**

#### What's Actually Happening:

1. **Work Styles → Big Five Mapping** (`docs/architecture/workstyle-to-big5-contract.md`):
   - 21 O*NET Work Styles are mapped to Big Five dimensions via simple averaging
   - Example: `Big5_O = mean(Innovation, Intellectual_Curiosity, Tolerance_for_Ambiguity)`
   - This is a **reasonable heuristic** but **NOT empirically validated** for Vietnamese context

2. **User Big Five → Occupation Work Fit**:
   - User takes Mini-IPIP (20 items) → gets Big Five scores
   - Occupation has Big Five profile derived from work styles
   - Euclidean similarity calculates fit
   - **Problem:** This assumes work-style-derived Big Five is comparable to self-reported Big Five

3. **RIASEC ↔ Big Five Connection**:
   - **There is NO direct RIASEC ↔ Big Five bridge in the current implementation**
   - They are treated as **independent assessment dimensions**
   - RIASEC → `interest_fit` (Pearson correlation)
   - Big Five → `work_fit` (Euclidean similarity)
   - Combined via weighted sum (0.60 / 0.20 / 0.20)

#### Scientific Validity Concerns:

| Issue | Severity | Notes |
|-------|----------|-------|
| Work Styles → Big Five mapping not validated | **MEDIUM** | O*NET work styles and Big Five measure different constructs; mapping is defensible but not empirically proven |
| Mini-IPIP only 2 items/dimension in demo | **HIGH** | Full Mini-IPIP has 4 items/dimension; your demo has only 2 (see `assessment_definitions.yaml`) |
| No Vietnamese normative data | **MEDIUM** | Big Five scores use min-max normalization, not population percentiles |
| EQ SJT only 4 items | **HIGH** | Too few for reliable measurement; clearly a demo scaffold |

### Recommendation:
**Keep the current approach BUT label it correctly:**
- ✅ Work-style-derived Big Five is acceptable for **occupational profiling** (it's what O*NET provides)
- ✅ Self-reported Big Five (Mini-IPIP) is acceptable for **user profiling**
- ⚠️ The **comparison** between them is a **heuristic fit score**, not a psychometrically validated match
- 📌 **Action:** Add metadata flags to results indicating `"work_fit_is_heuristic_not_validated"`

---

## 🎯 NEXT-STEP IMPLEMENTATION RECOMMENDATIONS

### ✅ RAG Implementation Plan Created

I've created a comprehensive, consolidated implementation plan in **`RAG_IMPLEMENTATION_PLAN.md`** with:

1. ✅ **6 detailed phases** (Dataset Download → UI Enhancement)
2. ✅ **Semantic mapping only** (NO manual mapping, as requested)
3. ✅ **Clear goals per phase** with deliverables and success criteria
4. ✅ **Comprehensive testing plan** (unit tests, integration tests, manual testing)
5. ✅ **Expected output format** (before/after comparison)
6. ✅ **Success metrics** and known limitations

### Key Decisions Made:

| Decision | Rationale |
|----------|-----------|
| **Semantic mapping only** | No manual O*NET ↔ VietJobs mapping; use embeddings |
| **FAISS for vectors** | Simple file-based storage, no database server needed |
| **Template-based narratives** | Deterministic, free, auditable (Option A as agreed) |
| **2 datasets** | VietJobs (market context) + Career Guidance (explanation content) |
| **No ranking changes** | RAG only adds context, doesn't modify deterministic scores |

### Implementation Timeline:
- **Total:** 17-23 hours (3-4 days focused work)
- **Phase 1-2:** Dataset download + index building (5-7 hours)
- **Phase 3-4:** Retrieval + narrative generation (7-9 hours)
- **Phase 5-6:** Pipeline integration + UI enhancement (5-7 hours)

---

**Ready to start implementing?** See `RAG_IMPLEMENTATION_PLAN.md` for the complete technical specification.

---

## 📚 REFERENCES & RESOURCES

### HuggingFace Datasets to Explore:
- Search: https://huggingface.co/datasets?search=career+guidance
- Search: https://huggingface.co/datasets?search=occupation+O*NET
- Search: https://huggingface.co/datasets?search=Vietnam+job+market

### Embedding Models:
- `intfloat/multilingual-e5-base` (already in your manifest)
- Alternative: `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`

### Vector Stores (Lightweight):
- FAISS: https://github.com/facebookresearch/faiss
- ChromaDB: https://www.trychroma.com/
- Qdrant: https://qdrant.tech/

### RAG Frameworks (Optional):
- LangChain: https://python.langchain.com/
- LlamaIndex: https://www.llamaindex.ai/
- Custom (recommended for MVP): Keep it simple

---

**Next Step:** Confirm this recommendation, and I'll start implementing Phase 1 (Dataset Bootstrap & RAG Foundation).
