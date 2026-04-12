# Test Spec: O*NET Excel Integration And Assessment UI

## Goal
Verify that the new O*NET Excel files are integrated safely through generated artifacts, that the assessment bank is upgraded to real source-backed questionnaires where planned, that runtime remains deterministic and occupation-first, and that a minimal assessment UI works end-to-end.

## Assessment Bank Checks
1. Assessment config explicitly records the chosen source forms:
   - default RIASEC: O*NET Interest Profiler 30
   - default Big Five: IPIP 20
   - optional upgrade path documented for 60 / 50
2. Each item bank has provenance/version metadata
3. Reverse-scoring rules for Big Five are explicit and test-covered
4. Temporary hand-authored POC wording is either removed or clearly versioned/deprecated

## Contract Checks
1. `docs/architecture/onet-ingestion-contract.md` exists
2. `docs/architecture/workstyle-to-big5-contract.md` exists
3. Contract explicitly states:
   - `OI` used for numeric ranking
   - `IH` preserved only as optional explanation metadata
   - `WI` used for numeric work-style source
   - `DR` preserved only as explanation/salience metadata
   - join policy
   - fallback policy
   - versioning/provenance fields
   - explicit EQ decision

## Generation Tests
1. Generation script runs successfully from local Excel sources
2. Expected artifacts are produced:
   - `occupation_catalog`
   - `occupation_interest_profiles`
   - `occupation_workstyles_raw`
   - `occupation_workfit_profiles`
3. Artifact metadata fields exist:
   - source file
   - generated_at
   - transform version
   - normalization/version fields
4. Row-count sanity:
   - rankable occupations = `Occupation Data ∩ Interests`
   - work styles may be fewer and must not silently shrink the rankable set

## Runtime Tests
1. Runtime no longer depends on direct `.xlsx` parsing
2. Runtime loads generated artifacts successfully
3. Missing work-style profile yields `work_fit = 0.5`
4. Missing market evidence yields `market_fit = 0.5`
5. `/recommend` remains occupation-first only

## API / CLI Tests
1. `career-dna-poc score` still works
2. `career-dna-poc recommend` still works
3. `/assessment-definitions` still returns current question sets
4. `/recommend` returns:
   - top-K occupations
   - component scores
   - version metadata
5. If mode selection is implemented, question-bank selection resolves correctly for:
   - demo mode = 30 / 20
   - extended mode hidden, disabled, or explicitly unavailable until implemented

## Regression Tests
Add/maintain tests for:
- `OI` vs `IH` transform behavior
- `WI` vs `DR` transform behavior
- join cardinality
- fallback behavior
- deterministic ranking output
- assessment item-bank provenance and scoring rules

## UI Tests
1. Assessment page loads
2. Questions render from `/assessment-definitions`
3. UI exposes a mode / question-count option
4. Default selection is demo mode (`RIASEC 30 + Big Five 20`)
5. Form submission reaches `/recommend`
6. Results page shows:
   - occupation title
   - `interest_fit`
   - `work_fit`
   - `market_fit`
   - `overall_score`
   - short description
7. No major-first fields appear

## Manual Verification
1. Run service locally
2. Open assessment UI
3. Select demo mode
4. Answer RIASEC + Big Five + EQ-style SJT questions
5. Submit
6. Confirm top-K occupations render correctly
7. Confirm output remains occupation-first

## Exit Criteria
- Real source-backed assessment bank is wired in for the chosen RIASEC and Big Five forms
- Default demo experience uses `RIASEC 30 + Big Five 20`
- Contract docs exist and are explicit
- Generation artifacts build correctly
- Runtime passes tests using generated artifacts
- Existing test suite stays green
- UI flow works locally end-to-end
