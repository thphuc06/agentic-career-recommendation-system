# Test Spec: Occupation-First Deterministic MVP

## Verification Goals
- Confirm the repo has fully migrated from major-first deterministic output to occupation-first deterministic output.
- Confirm scoring and ranking are deterministic, traceable, and reproducible.
- Confirm the demo UI works locally without major mapping or agentic AI in the critical path.

## Contract Checks
1. `docs/decisions/adr-occupation-first-deterministic-v1.md` exists.
2. `docs/architecture/occupation-scoring-contract.md` exists.
3. The scoring contract explicitly defines:
   - RIASEC similarity metric
   - work-fit comparison contract
   - market provenance/normalization/freshness/missing-data rules
   - partial-data policy
   - version metadata fields

## Unit Tests

### Scoring
- Fixed assessment input produces stable normalized assessment outputs.
- `interest_fit` is deterministic for:
  - identical vectors
  - inverse-shaped vectors
  - zero-variance vectors
- `overall_score` exactly follows `0.60 / 0.20 / 0.20`.

### Loaders
- occupation identity loader rejects missing `onet_soc_code`
- interest loader rejects incomplete RIASEC rows
- work-fit loader handles malformed rows clearly
- market loader validates provenance/snapshot metadata

### Partial-data policy
- missing work-fit uses neutral default and sets missing-data metadata
- missing market uses neutral default and sets missing-data metadata
- missing identity or RIASEC excludes the occupation from ranking

## Integration Tests
- `run_pipeline()` returns occupation candidates end-to-end
- `/recommend` returns occupation-first schema
- `/assessment-definitions` remains usable by the UI
- CLI commands (`demo`, `score`, `recommend`) reflect occupation-first output
- version metadata propagates into returned results

## Migration Verification
- no primary code path requires `data/fixtures/major_taxonomy.yaml`
- no passing test still treats major as the primary recommendation object
- deprecated major-first docs/files are intentionally removed or marked

## UI Smoke Tests
1. Start local server
2. Open assessment page
3. Submit valid responses
4. Confirm top-K occupations render
5. Confirm each result shows:
   - title
   - description or summary
   - `interest_fit`
   - `work_fit`
   - `market_fit`
   - `overall_score`
6. Confirm no major mapping appears in the v1 UI
7. Confirm traceability/version metadata is available in a details/debug view or payload

## Regression Checks
- `/health` returns success
- deterministic scoring remains reproducible across repeated runs
- docs, API examples, CLI output, and UI tell the same occupation-first story

## Exit Criteria
- All contract checks pass
- Unit and integration tests pass
- UI smoke flow passes locally
- No unresolved major-first primary-path assertions remain
