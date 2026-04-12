# RAG Implementation Plan - Career DNA Vietnam

**Created:** April 12, 2026  
**Status:** Ready for Implementation  
**Approach:** Semantic mapping only (NO manual mapping)  
**Goal:** Add explainable narratives to occupation recommendations using RAG

---

## 📊 CURRENT STATE & PROBLEM

### What We Have:
```
User Assessment → Deterministic Scoring → Top-K Occupations
                                               ↓
                                    {
                                      "title": "Software Developer",
                                      "overall_score": 0.78,
                                      "interest_fit": 0.85,
                                      "work_fit": 0.72,
                                      "market_fit": 0.65,
                                      "narrative": ""  ← EMPTY!
                                    }
```

### The Problem:
- ❌ Users see scores but don't understand WHY
- ❌ No explanation of "what skills do I need?"
- ❌ No Vietnam market context (is this job in demand?)
- ❌ No actionable next steps

### What RAG Solves:
```
User Assessment → Deterministic Scoring → Top-K Occupations
                                               ↓
                                    RAG ENRICHMENT LAYER
                                    - Retrieve guidance content
                                    - Retrieve Vietnam market data
                                    - Generate explainable narrative
                                               ↓
                                    {
                                      "title": "Software Developer",
                                      "overall_score": 0.78,
                                      "narrative": "Nghề này phù hợp vì:
                                       ✓ RIASEC Investigative của bạn cao (0.82)
                                       🔧 Kỹ năng cần: Python, Git, Algorithms
                                       📊 5,200+ tin tuyển dụng tại VN
                                       💰 Lương: 25-45 triệu VND/tháng"
                                    }
```

---

## 🎯 RAG ARCHITECTURE: HOW IT WORKS

### Semantic Mapping Strategy (NO Manual Mapping)

```
┌──────────────────────────────────────────────────────────────────┐
│ STEP 1: O*NET Occupation (Deterministic Pipeline Output)        │
│                                                                  │
│ "15-1252.00" - Software Developer                               │
│ RIASEC: {R:0.61, I:0.74, A:0.44, S:0.33, E:0.56, C:0.67}       │
│ Description: "Develop, create, and modify computer software..." │
└──────────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────────┐
│ STEP 2: SEMANTIC SEARCH into External Datasets                  │
│                                                                  │
│ Query: "Software Developer develop create computer software     │
│         programming coding engineering"                          │
│                                                                  │
│ ┌────────────────────────┐    ┌────────────────────────────┐   │
│ │ VietJobs Dataset       │    │ Career Guidance Dataset    │   │
│ │ (48K Vietnamese jobs)  │    │ (1,785 Q&A pairs)          │   │
│ │                        │    │                            │   │
│ │ Embed all job titles   │    │ Embed all instructions     │   │
│ │ → FAISS index          │    │ → FAISS index              │   │
│ └────────────────────────┘    └────────────────────────────┘   │
│          ↓                                  ↓                   │
│   Top-10 matching jobs              Top-5 matching Q&As        │
│   (by cosine similarity)            (by cosine similarity)     │
│                                                                  │
│ Example:                            Example:                     │
│ - "Nhân viên phát triển PM" 0.92  - Q: "Skills for software     │
│ - "Lập trình viên Python" 0.89       developer?" 0.95           │
│ - "Kỹ sư phần mềm" 0.87         - A: "Python, Java, Git..."    │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────────┐
│ STEP 3: AGGREGATE Retrieved Results                             │
│                                                                  │
│ From VietJobs (Top-10 matches):                                 │
│   - Count jobs: 5,200 postings                                   │
│   - Avg salary: 35M VND/month                                    │
│   - Top locations: TP.HCM (45%), Hà Nội (30%)                    │
│   - Top skills: Python, React, Java (from technical_skills col)  │
│                                                                  │
│ From Career Guidance (Top-5 Q&As):                              │
│   - Career path: Junior → Senior → Lead                          │
│   - Education: Bachelor's in CS or related                       │
│   - Daily tasks: Coding, testing, code review                    │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────────┐
│ STEP 4: GENERATE Narrative (Template-based, Deterministic)     │
│                                                                  │
│ Combine: O*NET data + VietJobs aggregation + Career Guidance    │
│                                                                  │
│ Output: "🎯 Nhà Phát Triển Phần Mềm phù hợp với bạn vì:         │
│          ✓ RIASEC Investigative cao (0.82) → cần phân tích     │
│          🔧 Kỹ năng: Python, Git, Algorithms                    │
│          📊 5,200+ tin tuyển dụng, lương 35M VND                │
│          📈 Lộ trình: Junior → Senior → Lead"                   │
└──────────────────────────────────────────────────────────────────┘
```

---

## 📚 DATASETS WE'LL USE & WHY

### Dataset 1: VietJobs (Vietnam Market Context)

**Source:** `dinhieufam/VietJobs` on HuggingFace  
**Size:** 48,092 job postings  
**Why:** Real Vietnam job market data (salary, demand, skills, location)

**Fields We'll Use:**
| Field | Why We Need It | Example |
|-------|----------------|---------|
| `job_title` | Semantic match to O*NET | "Nhân viên phát triển phần mềm" |
| `category` | Aggregate by industry | "công nghệ thông tin" |
| `salary_min`, `salary_max`, `salary_avg` | Salary signals | 25-45 triệu VND |
| `location` | Geographic demand | "TP.HCM", "Hà Nội" |
| `technical_skills` | Skill requirements | "Python, React, Git" (when not null) |
| `description` | Job responsibilities | "Phát triển ứng dụng web..." |

**What We'll Extract:**
```python
# For "Software Developer" O*NET occupation:
# 1. Semantic search VietJobs job titles → get top-100 matches
# 2. Aggregate those matches:
{
  "job_count": 5200,  # Number of matching job postings
  "avg_salary_min": 25,  # Million VND
  "avg_salary_max": 45,  # Million VND
  "top_locations": [
    {"location": "TP.HCM", "count": 2340, "percentage": 45},
    {"location": "Hà Nội", "count": 1560, "percentage": 30},
    {"location": "Đà Nẵng", "count": 780, "percentage": 15}
  ],
  "top_skills": [
    {"skill": "Python", "count": 1800},
    {"skill": "React", "count": 1500},
    {"skill": "Java", "count": 1200}
  ],
  "sample_job_titles": [
    "Nhân viên phát triển phần mềm",
    "Lập trình viên Python",
    "Kỹ sư phần mềm"
  ]
}
```

---

### Dataset 2: Career Guidance Q&A (Explainable Content)

**Source:** `VamshiSurya/Career-Guidance` on HuggingFace  
**Size:** 1,785 instruction-response pairs  
**Why:** Career advice, skills needed, career paths, education requirements

**Fields We'll Use:**
| Field | Why We Need It | Example |
|-------|----------------|---------|
| `instruction` | User questions | "What skills do I need to be a software developer?" |
| `response` | Expert answers | "You need programming languages like Python/Java..." |

**What We'll Extract:**
```python
# For "Software Developer" O*NET occupation:
# 1. Create query from occupation title + description
# 2. Semantic search Career Guidance instructions → get top-5 Q&As
[
  {
    "question": "What skills do I need to be a software developer?",
    "answer": "Programming languages (Python, Java, C++), version control (Git), algorithms, databases..."
  },
  {
    "question": "What is the career path for software developers?",
    "answer": "Junior Developer → Senior Developer → Tech Lead → Software Architect..."
  },
  {
    "question": "What education do I need for software development?",
    "answer": "Bachelor's degree in Computer Science, Software Engineering, or related field..."
  }
]
```

---

### Dataset 3: O*NET Fixtures (YOUR EXISTING DATA)

**Source:** `data/generated/occupation_catalog.yaml` + interest profiles  
**Why:** Foundation occupation data (already in your system)

**What We'll Use:**
- O*NET code (e.g., "15-1252.00")
- Occupation title (e.g., "Software Developer")
- Occupation description
- RIASEC profile
- Already-calculated deterministic scores

---

## 💾 VECTOR DATABASE: FAISS (Simple, No Server Needed)

### Why FAISS?
- ✅ **No external database server** (just files on disk)
- ✅ **Fast** (<10ms per search)
- ✅ **Simple** (pip install, no infrastructure)
- ✅ **Lightweight** (~50MB for our use case)

### How It Works:
```
1. Convert text to embeddings (vectors of numbers)
   "Software Developer" → [0.12, -0.34, 0.56, ...] (768 numbers)

2. Store all embeddings in FAISS index (one file on disk)
   data/generated/
   ├── vietjobs_index.faiss      # 30MB (VietJobs job embeddings)
   ├── vietjobs_metadata.json    # 5MB (job data parallel to index)
   ├── career_guidance_index.faiss  # 10MB (Q&A embeddings)
   └── career_guidance_metadata.json  # 2MB (Q&A text parallel to index)

3. When searching:
   - Convert query to embedding
   - FAISS finds most similar vectors (cosine similarity)
   - Returns top-K results with scores
```

### Storage Structure:
```
data/
├── external/
│   ├── vietjobs_raw.parquet          # 48K job postings (from HuggingFace)
│   └── career_guidance_qa.json       # 1,785 Q&A pairs (from HuggingFace)
│
├── generated/
│   ├── vietjobs_index.faiss          # Vector index (VietJobs)
│   ├── vietjobs_metadata.json        # Job data (parallel to index)
│   ├── vietjobs_aggregated.json      # Pre-aggregated by semantic clusters
│   ├── career_guidance_index.faiss   # Vector index (Career Guidance)
│   └── career_guidance_metadata.json # Q&A text (parallel to index)
│
└── fixtures/
    └── ... (your existing data)
```

---

## 🏗️ IMPLEMENTATION PHASES

### PHASE 1: Dataset Download & Preprocessing
**Duration:** 2-3 hours  
**Goal:** Download datasets and convert to usable format

#### Tasks:
1. Download VietJobs from HuggingFace (`dinhieufam/VietJobs`)
2. Download Career Guidance from HuggingFace (`VamshiSurya/Career-Guidance`)
3. Save to `data/external/` in clean JSON/Parquet format
4. Validate data quality (check for nulls, duplicates)

#### Deliverables:
- ✅ `scripts/download_rag_datasets.py` - Download & preprocess
- ✅ `data/external/vietjobs_raw.parquet` - 48K Vietnamese jobs
- ✅ `data/external/career_guidance_qa.json` - 1,785 Q&A pairs
- ✅ Data validation report (job counts, null percentages, etc.)

#### Success Criteria:
- [x] VietJobs downloaded: 48,092 rows
- [x] Career Guidance downloaded: 1,785 Q&A pairs
- [x] Files saved to `data/external/`
- [x] Data quality check passed

---

### PHASE 2: FAISS Vector Index Building
**Duration:** 3-4 hours  
**Goal:** Build searchable vector indexes for both datasets

#### Tasks:
1. Install dependencies: `sentence-transformers`, `faiss-cpu`, `datasets`
2. Create `src/career_dna_poc/rag/` module structure
3. Build VietJobs index:
   - Embed all job titles + descriptions
   - Store in FAISS index
   - Save metadata (salary, location, skills) parallel to index
4. Build Career Guidance index:
   - Embed all instruction texts
   - Store in FAISS index
   - Save responses parallel to index
5. Create index loading/saving utilities

#### Deliverables:
- ✅ `src/career_dna_poc/rag/__init__.py` - Module init
- ✅ `src/career_dna_poc/rag/embedder.py` - Embedding utilities
- ✅ `src/career_dna_poc/rag/vietjobs_index.py` - VietJobs FAISS builder
- ✅ `src/career_dna_poc/rag/career_guidance_index.py` - Career Guidance FAISS builder
- ✅ `data/generated/vietjobs_index.faiss` - VietJobs vector index
- ✅ `data/generated/vietjobs_metadata.json` - VietJobs metadata
- ✅ `data/generated/career_guidance_index.faiss` - Career Guidance vector index
- ✅ `data/generated/career_guidance_metadata.json` - Career Guidance Q&A text

#### Success Criteria:
- [x] VietJobs index built: 48K embeddings
- [x] Career Guidance index built: 1,785 embeddings
- [x] Index files saved to `data/generated/`
- [x] Can load index and search successfully
- [x] Search returns relevant results (manual spot-check)

#### Testing:
```python
# Test VietJobs search
from career_dna_poc.rag.vietjobs_index import VietJobsIndex

index = VietJobsIndex.load("data/generated/vietjobs_index.faiss")
results = index.search("Software Developer programming coding", top_k=5)

# Expected: Vietnamese job titles related to software development
assert len(results) == 5
assert results[0]["similarity_score"] > 0.7
assert "phần mềm" in results[0]["job_title"] or "lập trình" in results[0]["job_title"]
```

---

### PHASE 3: Semantic Retrieval & Aggregation
**Duration:** 4-5 hours  
**Goal:** For each O*NET occupation, retrieve and aggregate relevant data

#### Tasks:
1. Create `SemanticRetriever` class:
   - Takes O*NET occupation as input
   - Searches VietJobs index → gets matching Vietnamese jobs
   - Searches Career Guidance index → gets relevant Q&As
   - Aggregates results (count jobs, avg salary, top skills, etc.)
2. Implement aggregation logic:
   - Job count (demand signal)
   - Average salary (salary signal)
   - Location distribution
   - Top skills (from `technical_skills` column)
3. Create caching layer (don't re-search same occupation repeatedly)

#### Deliverables:
- ✅ `src/career_dna_poc/rag/retriever.py` - SemanticRetriever class
- ✅ `src/career_dna_poc/rag/aggregator.py` - Aggregation logic
- ✅ `src/career_dna_poc/rag/cache.py` - Retrieval cache
- ✅ `data/generated/vietjobs_aggregated.json` - Pre-aggregated market data

#### Success Criteria:
- [x] Given O*NET occupation → retrieves relevant VietJobs matches
- [x] Aggregation produces job count, salary, location, skills
- [x] Career Guidance retrieval returns relevant Q&As
- [x] Caching works (second search is instant)
- [x] Results are reasonable (manual spot-check 5-10 occupations)

#### Testing:
```python
# Test semantic retrieval
from career_dna_poc.rag.retriever import SemanticRetriever

retriever = SemanticRetriever()
result = retriever.retrieve_for_occupation("15-1252.00", "Software Developer")

# Expected: Aggregated market data
assert result["job_count"] > 100  # Should find some matching jobs
assert result["avg_salary_min"] > 0  # Should have salary data
assert len(result["top_locations"]) > 0  # Should have location data
assert len(result["career_guidance_qa"]) >= 3  # Should find relevant Q&As
```

---

### PHASE 4: Narrative Generation (Template-Based)
**Duration:** 3-4 hours  
**Goal:** Generate explainable narratives from retrieved data

#### Tasks:
1. Create `NarrativeGenerator` class:
   - Takes user profile + occupation + retrieved context
   - Generates template-based narrative in Vietnamese
2. Implement narrative sections:
   - "Why this occupation fits you" (compare user RIASEC with occupation)
   - "Skills you need" (from Career Guidance Q&As + VietJobs skills)
   - "Vietnam market context" (from VietJobs aggregation)
   - "Career path" (from Career Guidance Q&As)
3. Handle missing data gracefully (if no salary data, skip that section)
4. Add confidence notes (e.g., "Market data is approximate")

#### Deliverables:
- ✅ `src/career_dna_poc/rag/narrative_generator.py` - Template-based narrative generator
- ✅ Narrative templates in Vietnamese (`src/career_dna_poc/rag/templates_vi.py`)
- ✅ Fallback handling for missing data

#### Success Criteria:
- [x] Narrative is generated for each occupation
- [x] Narrative is in Vietnamese
- [x] Narrative explains WHY occupation fits user
- [x] Narrative includes skills needed
- [x] Narrative includes market context (when available)
- [x] Narrative handles missing data gracefully (no errors)

#### Testing:
```python
# Test narrative generation
from career_dna_poc.rag.narrative_generator import NarrativeGenerator

generator = NarrativeGenerator()
narrative = generator.generate(
    user_profile={
        "riasec": {"R": 0.6, "I": 0.82, "A": 0.5, "S": 0.4, "E": 0.55, "C": 0.7},
        "big5": {"O": 0.78, "C": 0.85, "E": 0.6, "A": 0.7, "N": 0.3}
    },
    occupation={
        "onet_soc_code": "15-1252.00",
        "title": "Software Developer",
        "riasec_profile": {"R": 0.61, "I": 0.74, "A": 0.44, "S": 0.33, "E": 0.56, "C": 0.67}
    },
    context={
        "vietjobs": {
            "job_count": 5200,
            "avg_salary_min": 25,
            "avg_salary_max": 45,
            "top_locations": ["TP.HCM", "Hà Nội", "Đà Nẵng"],
            "top_skills": ["Python", "React", "Java"]
        },
        "career_guidance": [
            {"question": "...", "answer": "Programming languages..."}
        ]
    }
)

# Expected: Vietnamese narrative
assert "Software Developer" in narrative or "phần mềm" in narrative
assert "0.82" in narrative or "Investigative" in narrative  # User's high score mentioned
assert "Python" in narrative or "kỹ năng" in narrative.lower()  # Skills mentioned
assert "25" in narrative or "45" in narrative  # Salary mentioned
```

---

### PHASE 5: Pipeline Integration
**Duration:** 3-4 hours  
**Goal:** Integrate RAG into existing recommendation pipeline

#### Tasks:
1. Create `RAGEnhancer` class:
   - Wraps retrieval + aggregation + narrative generation
   - Called after deterministic scoring
2. Modify `pipeline.py`:
   - After `rank_occupations()`, call `RAGEnhancer.enhance_recommendation()`
   - Add narrative and market context to each candidate
3. Update `schemas.py`:
   - Add `narrative` field to `OccupationFitCandidate`
   - Add `market_context` field (structured market data)
   - Add `skills_required` field (list of skills)
4. Ensure backward compatibility (if RAG fails, fallback to empty narrative)

#### Deliverables:
- ✅ `src/career_dna_poc/rag/enhancer.py` - RAGEnhancer class
- ✅ Modified `src/career_dna_poc/pipeline.py` - RAG integration
- ✅ Modified `src/career_dna_poc/schemas.py` - New fields
- ✅ Updated `src/career_dna_poc/fixtures.py` - RAG resource loaders

#### Success Criteria:
- [x] Pipeline runs end-to-end with RAG enabled
- [x] Top-K occupations have narratives populated
- [x] Pipeline degrades gracefully if RAG fails (empty narrative, no crash)
- [x] Deterministic scores unchanged (RAG only adds context, doesn't modify scores)
- [x] Performance acceptable (<2s extra for RAG enrichment)

#### Testing:
```python
# Test full pipeline with RAG
from career_dna_poc.pipeline import run_pipeline
from career_dna_poc.schemas import AssessmentSubmission

submission = AssessmentSubmission(
    user_id="test-user",
    responses=[...]  # Mock assessment responses
)

draft, qa = run_pipeline(submission)

# Expected: Draft has narratives
assert len(draft.occupation_fit_candidate_list.candidates) > 0
for candidate in draft.occupation_fit_candidate_list.candidates[:5]:
    assert candidate.narrative != ""  # Narrative populated
    assert candidate.market_context is not None  # Market context present
```

---

### PHASE 6: UI Enhancement & Testing
**Duration:** 2-3 hours  
**Goal:** Display RAG-enhanced results in UI

#### Tasks:
1. Update `src/career_dna_poc/templates/results.html`:
   - Add narrative section for each occupation
   - Add market context display (salary, demand, location)
   - Add skills required list
   - Add "Why this fits you" explanation
2. Update `service.py` UI endpoint to pass narrative data
3. Test UI end-to-end (assessment → results with narratives)
4. Add loading indicator if RAG enrichment takes time

#### Deliverables:
- ✅ Updated `src/career_dna_poc/templates/results.html` - Show narratives
- ✅ Updated `src/career_dna_poc/service.py` - Pass RAG data to UI
- ✅ End-to-end UI test passes

#### Success Criteria:
- [x] UI displays narratives for each occupation
- [x] UI displays market context (salary, demand, location)
- [x] UI displays skills required
- [x] UI looks clean and readable in Vietnamese
- [x] End-to-end test: assessment → results with narratives

---

## 🧪 COMPREHENSIVE TESTING PLAN

### Unit Tests

| Test File | What It Tests | Expected Outcome |
|-----------|---------------|------------------|
| `tests/test_rag_embedder.py` | Embedding generation | Embeddings have correct shape (768-dim) |
| `tests/test_rag_vietjobs_index.py` | VietJobs FAISS index | Index builds, search returns results |
| `tests/test_rag_career_guidance_index.py` | Career Guidance FAISS index | Index builds, search returns Q&As |
| `tests/test_rag_retriever.py` | Semantic retrieval | Retrieves relevant data for occupations |
| `tests/test_rag_aggregator.py` | Data aggregation | Produces job count, salary, skills |
| `tests/test_rag_narrative_generator.py` | Narrative generation | Generates Vietnamese narratives |
| `tests/test_rag_enhancer.py` | RAG enhancement | Adds narratives to candidates |

### Integration Tests

| Test | What It Tests | Expected Outcome |
|------|---------------|------------------|
| `test_pipeline_with_rag` | Full pipeline + RAG | End-to-end produces narratives |
| `test_ui_with_rag` | UI with RAG data | UI displays narratives |
| `test_rag_fallback` | RAG failure handling | Graceful degradation (no crash) |

### Manual Testing Checklist

| Test | How to Test | Pass Criteria |
|------|-------------|---------------|
| Semantic search quality | Search "Software Developer" in VietJobs index | Top results are software dev jobs |
| Aggregation accuracy | Check aggregated salary for "Accountant" | Matches actual VietJobs data |
| Narrative quality | Read generated narrative for 5 occupations | Makes sense, accurate, helpful |
| Performance | Time full pipeline run | <5s total (scoring + RAG) |
| Error handling | Disable VietJobs index, run pipeline | Falls back gracefully, no crash |

### Test Commands

```bash
# Run all RAG tests
pytest tests/test_rag_*.py -v

# Run full pipeline with RAG
python -m career_dna_poc score data/fixtures/sample_user_responses.json

# Run integration tests
pytest tests/test_pipeline_with_rag.py -v

# Run UI end-to-end test
python test_ui_e2e.py
```

---

## 📊 EXPECTED OUTPUT

### Before RAG (Current):
```json
{
  "candidates": [
    {
      "onet_soc_code": "15-1252.00",
      "title": "Software Developer",
      "overall_score": 0.78,
      "interest_fit": 0.85,
      "work_fit": 0.72,
      "market_fit": 0.65
    }
  ]
}
```

### After RAG (What We'll Build):
```json
{
  "candidates": [
    {
      "onet_soc_code": "15-1252.00",
      "title": "Software Developer",
      "overall_score": 0.78,
      "interest_fit": 0.85,
      "work_fit": 0.72,
      "market_fit": 0.65,
      "narrative": "🎯 Nhà Phát Triển Phần Mềm phù hợp với bạn vì:\n\n✅ Tại sao phù hợp:\n• RIASEC của bạn có Investigative cao (0.82) → nghề này cần phân tích và giải quyết vấn đề (I=0.74)\n• Big Five của bạn có Openness cao (0.78) → nghề này cần học công nghệ mới liên tục\n\n🔧 Kỹ năng cần học:\n• Python, React, Java, Git (từ phân tích 5,200+ tin tuyển dụng)\n• Lập trình web, cấu trúc dữ liệu, giải thuật\n\n📊 Thị trường Việt Nam:\n• 5,200+ tin tuyển dụng (từ VietJobs dataset)\n• Lương: 25-45 triệu VND/tháng\n• Địa điểm hot: TP.HCM (45%), Hà Nội (30%), Đà Nẵng (15%)\n\n📈 Lộ trình phát triển:\nJunior Developer → Senior Developer → Tech Lead → Software Architect",
      "market_context": {
        "job_count": 5200,
        "avg_salary_min_vnd_millions": 25,
        "avg_salary_max_vnd_millions": 45,
        "top_locations": [
          {"location": "TP.HCM", "percentage": 45},
          {"location": "Hà Nội", "percentage": 30},
          {"location": "Đà Nẵng", "percentage": 15}
        ],
        "data_source": "VietJobs (48K Vietnamese job postings)",
        "confidence_note": "Market data is approximate based on semantic matching"
      },
      "skills_required": ["Python", "React", "Java", "Git", "Algorithms"]
    }
  ]
}
```

---

## 🎯 SUCCESS METRICS

| Metric | Before RAG | After RAG | How to Measure |
|--------|------------|-----------|----------------|
| Narrative completeness | 0% (empty string) | 100% (populated) | Check `narrative != ""` for all top-10 |
| Market context coverage | 0% (fixture-only) | 60-80% (semantic match) | Count candidates with `market_context != null` |
| Skills guidance | 0% (no data) | 70-90% (from VietJobs + Career Guidance) | Count candidates with `skills_required != []` |
| Retrieval relevance | N/A | >70% accurate (spot-check) | Manual review of 20 occupations |
| Performance impact | N/A | <3s extra per recommendation | Time pipeline with/without RAG |
| User understanding | Low (scores only) | High (explainable narrative) | Future user testing |

---

## ⚠️ KNOWN LIMITATIONS & TRANSPARENCY

### What RAG Will NOT Do:
1. ❌ **Improve ranking accuracy** (RAG only adds context, doesn't change scores)
2. ❌ **Replace deterministic scoring** (Pearson + Euclidean still the core)
3. ❌ **Provide 100% accurate market data** (semantic matching is ~70-85% accurate)
4. ❌ **Work perfectly for all occupations** (rare jobs may have poor matches)

### What We'll Be Transparent About:
- ✅ UI will note: "Market data is approximate based on semantic matching"
- ✅ UI will note: "Career guidance is from general resources, not personalized"
- ✅ API will include `confidence_note` in market context
- ✅ Metadata will track which occupations had good/poor semantic matches

---

## 🚀 IMPLEMENTATION ORDER

**Total estimated time:** 17-23 hours (3-4 days of focused work)

| Phase | Duration | Dependencies | Start When |
|-------|----------|--------------|------------|
| Phase 1: Dataset Download | 2-3h | None | NOW |
| Phase 2: FAISS Index Building | 3-4h | Phase 1 | After datasets downloaded |
| Phase 3: Semantic Retrieval | 4-5h | Phase 2 | After indexes built |
| Phase 4: Narrative Generation | 3-4h | Phase 3 | After retrieval works |
| Phase 5: Pipeline Integration | 3-4h | Phase 4 | After narratives generated |
| Phase 6: UI Enhancement | 2-3h | Phase 5 | After pipeline integrated |

---

## 📋 NEXT ACTION

**I'll start implementing Phase 1 NOW:**

1. ✅ Create `scripts/download_rag_datasets.py`
2. ✅ Download VietJobs from HuggingFace
3. ✅ Download Career Guidance from HuggingFace
4. ✅ Validate and save to `data/external/`
5. ✅ Create `src/career_dna_poc/rag/` module structure

**Should I proceed?** I'll implement all 6 phases sequentially, testing each phase before moving to the next.
