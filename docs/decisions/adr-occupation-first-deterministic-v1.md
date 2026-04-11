# ADR: Occupation-First Deterministic V1

## Status

Accepted

## Decision

Career DNA Vietnam deterministic v1 will rank **occupations first**, keyed by `onet_soc_code`, and will treat that ranked occupation list as the primary recommendation object.

The deterministic critical path will:
- use structured assessment inputs only
- compute `interest_fit`, `work_fit`, and `market_fit`
- combine them with fixed weights of `0.60 / 0.20 / 0.20`
- return explicit score components plus version metadata

The deterministic critical path will **not**:
- require a major mapping layer
- require university-program mapping
- require agentic AI or autonomous reranking
- use free-form LLM psychometric scoring

## Drivers

- O*NET provides a stronger deterministic backbone for occupations than the current repo provides for major mapping.
- A broad occupation catalog is more defensible than a hand-built major bridge that does not yet have stable evidence.
- Occupation-first scoring keeps the ranking logic auditable, reproducible, and easier to test.
- Grade-12 users can still benefit from occupation-first guidance as an evidence-backed step before later major/program mapping exists.

## Alternatives Considered

- Keep deterministic v1 major-first and use occupations only as supporting evidence.
- Ship a hybrid occupation-to-major bridge in v1.
- Let an agentic layer rerank or reinterpret the deterministic shortlist in the critical path.

## Why Rejected

- Major-first depends on a bridge and taxonomy contract that is currently weaker than the occupation evidence base.
- A v1 bridge would add manual curation and drift risk before the occupation engine is proven.
- Agentic reranking would reduce auditability before the deterministic baseline is stable.

## Consequences

- `docs/architecture/occupation-scoring-contract.md` becomes a required Phase 1 contract artifact.
- Major mapping is explicitly post-v1 and must not block ranking or UI delivery.
- Occupation outputs must expose component scores and missing-data flags.
- Market evidence remains supportive, not dominant, and must carry provenance plus freshness metadata.
- Work-fit must come from a versioned derived artifact rather than ad hoc runtime heuristics.
- Pearson similarity edge-case handling must be frozen before ranking code lands.
