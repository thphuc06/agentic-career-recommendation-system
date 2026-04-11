# PRD: Occupation-First Deterministic MVP

## Summary
Shift the repository's deterministic v1 baseline from major-first to occupation-first. The first demo should score structured assessment responses, rank top-K occupations deterministically, and present them in a simple local test UI. Major mapping, RAG, and agentic reasoning are explicitly deferred from the critical path.

## Goals
- Make occupation the primary recommendation object for deterministic v1.
- Keep the pipeline auditable, reproducible, and explainable.
- Use O*NET-backed occupation data keyed by `onet_soc_code`.
- Preserve user-chosen composite scoring weights:
  - `interest_fit = 0.60`
  - `work_fit = 0.20`
  - `market_fit = 0.20`
- Provide a minimal UI for completing the assessment and viewing top-K occupations.

## Non-Goals
- Major-group mapping in v1
- University program or school recommendation
- Agentic AI in the critical path
- Free-form LLM psychometric scoring
- Occupation-to-major bridge creation before the occupation engine is stable

## Product Decision
Adopt **occupation-first deterministic MVP** as the new repo baseline.

## Core Principles
1. Deterministic first, explainable always
2. Occupation-first baseline
3. Semantics before scoring
4. Honest handling of weak pillars
5. Domain migration, not cleanup
6. Traceability is required

## Brownfield Evidence
- `README.md` currently describes the scaffold as major-first.
- `docs/product/mvp-scope.md` currently frames major groups as the main output.
- `docs/architecture/major-taxonomy-and-crosswalk.md` centers a major-first contract.
- `src/career_dna_poc/matching.py` currently ranks major-like outputs.
- `data/fixtures/major_taxonomy.yaml` exists as a prototype major dataset.
- No O*NET occupation dataset or occupation-major bridge currently exists in the repo.
- No dedicated user-facing test UI currently exists in the inspected tree.

## Architectural Constraints
- O*NET is the strong source for occupation identity/content and RIASEC interest profiles.
- Work-fit and market are weaker, derived/supporting layers.
- Network access is restricted during current planning; external O*NET acquisition must be planned, not assumed executed.

## Delivery Phases

### Phase 0 — ADR and migration contract
- Add `docs/decisions/adr-occupation-first-deterministic-v1.md`
- Freeze the occupation-first v1 contract
- Mark major mapping as post-v1

### Phase 1 — Core scoring semantics contract
- Create `docs/architecture/occupation-scoring-contract.md`
- Lock:
  - exact RIASEC metric
  - OCEAN/Big Five -> occupation work-fit comparison contract
  - market evidence provenance/normalization/freshness/missing-data policy
  - partial-data policy
  - version metadata fields

### Phase 2 — Data bounded contexts and fixture contracts
- Define separate data layers:
  - occupation identity/content
  - interest fit
  - work-fit
  - market evidence
  - ranking policy
- Add normalized local fixture files keyed by `onet_soc_code`

### Phase 3 — Domain model migration and deprecation
- Remove major-first artifacts from the primary runtime path
- Deprecate or remove `major_taxonomy` dependencies
- Update schema names, endpoint semantics, CLI phrasing, and tests

### Phase 4 — Ranking pipeline implementation
- Replace major ranking with occupation ranking
- Compute:
  - `interest_fit`
  - `work_fit`
  - `market_fit`
  - `overall_score`
- Emit traceability/version metadata in outputs

### Phase 5 — API/CLI migration
- Update `/recommend` and CLI commands to return occupation-first outputs
- Keep `/assessment-definitions` as UI input source

### Phase 6 — Docs sweep
- Rewrite major-first docs after contracts are real
- Ensure repo narrative matches implementation

### Phase 7 — Test UI
- Build a narrow local UI on the existing Python/FastAPI scaffold
- Assessment entry + occupation results only

## Output Contract
Each occupation result should include:
- `onet_soc_code`
- `title`
- `description` or summary
- `interest_fit`
- `work_fit`
- `market_fit`
- `overall_score`
- `scoring_formula_version`
- `interest_profile_version`
- `workfit_mapping_version`
- `market_snapshot_version`
- optional missing-data flags

## Data Policy
- Identity + RIASEC are required for a rankable occupation.
- Missing work-fit or market values use neutral defaults.
- Weights remain fixed at `60/20/20`.
- Missingness must be exposed in metadata.

## Acceptance Criteria
1. Repo docs consistently describe deterministic v1 as occupation-first.
2. The pipeline ranks occupations, not majors.
3. The primary runtime flow no longer depends on `major_taxonomy.yaml`.
4. Outputs include explicit component scores and version metadata.
5. The local test UI shows top-K occupations only.
6. Work-fit and market policies are documented before ranking code lands.

## Risks
- Work-fit derivation remains underspecified unless Phase 1 is completed rigorously.
- Market evidence may be sparse or inconsistent for Vietnam-local v1 data.
- Major-first residue may survive in docs/tests/endpoints if migration is incomplete.
- UI scope may expand beyond a demo unless kept narrow.

## Follow-ups
- External O*NET acquisition/refresh workflow
- Better work-fit derivation methodology
- Improved Vietnam market evidence pipeline
- Later RAG/agentic explanation
- Later optional major inference from top occupations
