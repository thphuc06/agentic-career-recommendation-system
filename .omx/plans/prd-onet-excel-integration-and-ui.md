# PRD: O*NET Excel Integration And Assessment UI

## Summary
Integrate the newly added O*NET Excel source files into the occupation-first deterministic MVP through a contract-first generation pipeline, then add a minimal user-facing assessment UI that renders questions and returns top-K occupations.

## Current Ground Truth
- New raw source files in repo root:
  - `Occupation Data.xlsx`
  - `Interests.xlsx`
  - `Work Styles.xlsx`
- Current runtime still uses local fixture artifacts under `data/fixtures/`
- Current backend already supports:
  - deterministic scoring
  - occupation-first ranking
  - `/assessment-definitions`
  - `/recommend`
- Current assessment battery already exists:
  - RIASEC
  - Big Five
  - EQ-style SJT
- No real user-facing assessment UI exists yet

## Product Decision
Keep the deterministic MVP **occupation-first**. Use the 3 Excel files as **raw ingestion inputs**, not direct runtime data. Keep **market evidence fixture-based** for now. Add the minimal UI **after** the ingestion and transformation contract is frozen.

## In Scope
- Integrate official/real questionnaire sources for RIASEC and Big Five into the assessment bank
- Contract for transforming the 3 O*NET Excel files into normalized generated artifacts
- Offline artifact generation pipeline
- Runtime loader switch from hand-authored fixtures to generated occupation artifacts
- Minimal UI:
  - render assessment questions
  - submit responses
  - show top-K occupations
- Verification and regression coverage for the migration

## Out of Scope
- Major mapping
- Agentic AI in the critical path
- Raw `.xlsx` runtime loading
- Replacing market evidence with a new external source in this increment
- Chat, RAG, auth, polished frontend architecture

## Assessment Source-of-Truth Upgrade

### Goal
Replace the current POC-localized assessment wording with **real questionnaire source banks** wherever licensing and source terms allow, while preserving the occupation-first deterministic scoring path.

### RIASEC source of truth
- Preferred source: **official O*NET Interest Profiler**
- Recommended forms:
  - 30-item Mini-IP for demo/default UX
  - 60-item Short Form for later higher-rigor mode

### Big Five source of truth
- Preferred source: **official IPIP item bank**
- Recommended forms:
  - Mini-IPIP 20-item for demo/default UX
  - IPIP 50-item for later higher-rigor mode

### EQ-style SJT
- Remains internal for now
- Not replaced by the 3 new O*NET Excel files

### Licensing / source boundary
- O*NET Interest Profiler content must be integrated according to O*NET career exploration tool licensing/usage terms.
- IPIP items are the preferred source for Big Five because they are publicly reusable and closer to a proper source-of-truth item bank than the current POC fixture wording.
- Do not silently mix hand-authored questions with official items without explicit versioning and provenance.

### Default implementation decision for this increment
- **RIASEC default:** O*NET 30-item form
- **Big Five default:** IPIP 20-item form
- Keep an explicit later upgrade path:
  - RIASEC 60-item
  - Big Five 50-item

### Pullability / acquisition stance
- We should integrate the real item banks into the repo as normalized, versioned artifacts.
- Runtime should not depend on live fetching to serve questionnaire items.
- Implementation should assume:
  - source-backed questionnaires are pulled/curated once
  - stored as repo artifacts with provenance
  - then loaded locally by runtime/UI

## Data Contracts

### 1. Occupation Data.xlsx
Generates:
- `occupation_catalog`

Fields:
- `onet_soc_code`
- `title`
- `description`
- optional summary/tasks
- source metadata

### 2. Interests.xlsx
Generates:
- `occupation_interest_profiles`

Rules:
- use `Scale ID = OI` only for numeric ranking
- pivot `Element Name` into 6 RIASEC dimensions
- preserve `IH` only as optional explanation metadata
- define explicit normalization/version policy

### 3. Work Styles.xlsx
Generates:
- `occupation_workstyles_raw`
- then `occupation_workfit_profiles`

Rules:
- use `Scale ID = WI` as numeric source
- preserve `DR` only as explanation/salience metadata
- do not treat `DR` as fit magnitude

### 4. Work-fit translation contract
Must explicitly define:
- selected work-style dimensions
- mapping from O*NET work styles -> Big Five/OCEAN comparison space
- comparison metric
- whether EQ remains in numeric work-fit

Recommended v1 stance:
- remove EQ from numeric occupation work-fit unless a defensible source mapping exists
- keep EQ only in user snapshot / future explanation layer

### 5. Market layer
- keep current market fixture source unchanged:
  - `data/fixtures/occupation_market_evidence.yaml`
- do not invent market replacement data from the 3 Excel files

## Join And Fallback Policy
- rankable occupations = `Occupation Data` **inner join** `Interests`
- `Work Styles` = **left join**
- `Market` = **left join**

Fallbacks:
- missing work-style derived profile -> `work_fit = 0.5`
- missing market evidence -> `market_fit = 0.5`

## Generation Pipeline
Add an offline transformation pipeline that:
1. reads the 3 Excel files
2. applies explicit filtering/pivot/normalization rules
3. generates versioned runtime artifacts
4. keeps provenance metadata

Generated artifacts:
- `data/generated/occupation_catalog.yaml`
- `data/generated/occupation_interest_profiles.yaml`
- `data/generated/occupation_workstyles_raw.yaml`
- `data/generated/occupation_workfit_profiles.yaml`

Suggested script:
- `scripts/generate_onet_artifacts.py`

## Versioning / Provenance
Each generated artifact should carry:
- source filename
- source version/date where available
- `generated_at`
- transform version
- normalization policy version

Runtime-visible versions should include:
- `identity_version`
- `interest_profile_version`
- `workstyles_source_version`
- `workfit_mapping_version`
- `market_snapshot_version`

## UI Scope

### In scope
- render questions from `/assessment-definitions`
- allow user to choose questionnaire length / mode
- submit to `/recommend`
- show:
  - top-K occupations
  - `interest_fit`
  - `work_fit`
  - `market_fit`
  - `overall_score`
  - short description

### Out of scope
- major mapping
- chat
- RAG
- agentic explanation
- auth

Suggested files:
- `src/career_dna_poc/service.py`
- `src/career_dna_poc/templates/assessment.html`
- `src/career_dna_poc/templates/results.html`
- `src/career_dna_poc/static/...`

UI mode options for this increment:
- default `demo` mode:
  - RIASEC 30
  - Big Five 20
- optional future-ready `extended` mode placeholder:
  - reserved for RIASEC 60 + Big Five 50

## Execution Phases

### Phase 0 — Freeze runtime boundary and assessment source boundary
- document current fixture-based runtime truth
- document Excel files as raw-source inputs
- document current assessment fixture wording as temporary POC wording
- document target assessment source-of-truth upgrade:
  - O*NET 30-item as default RIASEC form
  - IPIP 20-item as default Big Five form
  - optional future 60 / 50 upgrade path

### Phase 1 — Freeze assessment-bank and ingestion contracts
- define the official assessment-bank contract:
  - default RIASEC form = 30
  - default Big Five form = 20
  - future optional expanded forms = 60 / 50
  - item provenance fields
  - scoring/reverse-scoring rules
  - versioning strategy
- `OI` vs `IH`
- `WI` vs `DR`
- normalization rules
- duplicate/missing-row policy
- Big Five translation contract
- EQ decision

### Phase 2 — Build offline generation pipeline
- create generated artifacts
- preserve provenance/versioning
- add assessment-bank import/curation artifacts so the runtime question set can move from temporary fixture wording to real source-backed question banks

Assessment artifacts to generate:
- `data/generated/assessment_riasec_30.yaml`
- `data/generated/assessment_big5_20.yaml`
- optional later:
  - `data/generated/assessment_riasec_60.yaml`
  - `data/generated/assessment_big5_50.yaml`

### Phase 3 — Switch runtime loaders
- prefer generated catalog/interests/workfit artifacts
- keep current market fixture
- switch assessment definitions to the approved source-backed item banks

### Phase 4 — Add minimal assessment UI
- form -> submit -> results page
- add questionnaire mode selector
  - default = `demo` (30 / 20)
  - future-ready placeholder for `extended` (60 / 50)

### Phase 5 — Docs and run-path cleanup
- update run instructions
- document generated artifacts and boundaries

## Acceptance Criteria
1. Assessment definitions are backed by explicit source-of-truth item banks for:
   - RIASEC default = O*NET 30-item form
   - Big Five default = IPIP 20-item form
2. Raw `.xlsx` files are not loaded directly at runtime.
3. Generated artifacts are created reproducibly and versioned.
4. Runtime uses generated occupation catalog/interests/workfit artifacts.
5. Market evidence remains explicit and fixture-based.
6. `/recommend` remains occupation-first and deterministic.
7. User can fill in a UI form and see top-K occupations with component scores.
8. UI exposes a mode/question-count option with default demo mode = 30 / 20.
9. No major-first fields appear in the UI path.

## Risks
- Work-style -> Big Five translation may be weak unless clearly defined
- Incorrect `OI/IH` or `WI/DR` handling can distort ranking
- Direct replacement without contract freeze could break a currently working runtime
- UI work can drift if tied to unstable output contracts

## Follow-Ups
- replace current market evidence with a better source later
- revisit EQ as derived/explanatory signal later
- richer explanation and RAG later
- enable 60 / 50 assessment upgrade path when demo flow is stable
