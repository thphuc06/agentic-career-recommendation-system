# Major Taxonomy And Crosswalk (Deferred Post-v1)

## Status

This document is retained as a later-phase planning artifact only.

Deterministic v1 is now governed by:
- `docs/decisions/adr-occupation-first-deterministic-v1.md`
- `docs/architecture/occupation-scoring-contract.md`

## Current Rule

For launch MVP, the primary recommendation contract is **occupation-first**, not major-first.

That means this crosswalk is **not** part of:
- the deterministic ranking path
- the v1 output contract
- the v1 UI contract
- any required test or acceptance gate for the MVP

## What This File Still Covers

The only allowed use of a major bridge after v1 is as a downstream explanatory layer once the occupation engine is stable.

Potential future artifacts:

### `major_taxonomy_entry`

Represents:
- major cluster
- aliases
- optional school/program mapping
- related occupations

### `occupation_to_major_bridge`

Represents:
- downstream mapping from occupations to major families or programs
- explicitly non-authoritative for deterministic v1
- optional and curated, not assumed to exist for every occupation

## Guardrails

Until post-v1 work is explicitly approved:
- do not require this bridge for occupation ranking
- do not block results on missing major mappings
- do not present mapped majors as the primary truth object
- do not use this bridge to overwrite occupation scores
