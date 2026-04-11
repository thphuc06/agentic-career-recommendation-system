# Occupation Scoring Contract

## Purpose

This document freezes the deterministic v1 ranking contract for the occupation-first MVP.

Use this contract for:
- ranking behavior
- loader validation
- partial-data handling
- score metadata
- regression tests

## Canonical Ranked Object

The primary recommendation object is an occupation keyed by `onet_soc_code`.

Minimum rankable occupation fields:
- `onet_soc_code`
- `title`
- full six-dimension `interest_profile`
- `interest_profile_version`

Supporting but optional rank-time fields:
- `workfit_profile_version`
- `market_snapshot_version`
- descriptive summary fields for UI output

If `onet_soc_code` or any required RIASEC dimension is missing, the occupation is **not rankable**.

## Ordered Dimensions

All RIASEC vectors must use this fixed order:

`[R, I, A, S, E, C]`

All work-fit vectors must use this fixed order:

`[openness, conscientiousness, extraversion, agreeableness, emotional_stability]`

Where:
- `emotional_stability = 1 - neuroticism`
- all runtime vectors are normalized to `[0.0, 1.0]`

## Component Scores

### 1) `interest_fit`

`interest_fit` is the dominant ranking signal and uses Pearson correlation over the ordered six-dimension RIASEC vectors.

Formula:
1. compute raw Pearson `r` in `[-1.0, 1.0]`
2. convert to fit score with `(r + 1) / 2`
3. round to 4 decimal places

#### Pearson edge-case behavior

If Pearson is undefined because one or both vectors have zero variance:
- if both vectors are exactly equal element-by-element, set `interest_fit = 1.0`
- otherwise set `interest_fit = 0.5`
- add metadata flag `interest_fit_edge_case = "zero_variance"`

This keeps the outcome deterministic and avoids silently inventing directional evidence from flat vectors.

### 2) `work_fit`

`work_fit` is a secondary deterministic signal based on a versioned derived occupation artifact, not on ad hoc runtime prompting.

Required artifact:
- `occupation_workfit_profiles_v1`

Each row must be keyed by `onet_soc_code` and include:
- `onet_soc_code`
- `workfit_mapping_version`
- `source_work_styles_version`
- `vector.openness`
- `vector.conscientiousness`
- `vector.extraversion`
- `vector.agreeableness`
- `vector.emotional_stability`
- optional `derivation_notes`

User work-fit vector:
- derived from normalized Big Five outputs
- uses `1 - neuroticism` for `emotional_stability`
- may carry EQ-style annotations for explanation, but those annotations do not change the v1 numeric formula

Comparison formula:
1. compute cosine similarity between the user work-fit vector and the occupation work-fit vector
2. clamp to `[0.0, 1.0]`
3. round to 4 decimal places

If the occupation work-fit artifact is missing or invalid:
- set `work_fit = 0.5`
- add metadata flag `missing_work_fit = true`

### 3) `market_fit`

`market_fit` is a supportive deterministic signal backed by curated evidence snapshots.

Required artifact:
- `occupation_market_snapshots_v1`

Each row must include:
- `onet_soc_code`
- `market_snapshot_version`
- `region_scope`
- `source_type`
- `source_name`
- `observed_at`
- `normalized_at`
- `fresh_until`
- normalized `market_fit`
- optional demand/salary/trend subfields

#### Market evidence policy

Allowed source hierarchy:
1. official Vietnam public sources and statistics
2. curated Vietnam labor-market reports or vetted job-market aggregations with capture dates
3. occupation semantics sources such as O*NET for identity/context only, not as Vietnam demand truth

Disallowed as primary market truth:
- LLM-generated claims without stored provenance
- undated scraped snippets
- inferred demand scores without a stored source reference

Freshness policy:
- if a region-specific snapshot exists and is still within `fresh_until`, use it
- otherwise fall back to the newest Vietnam-wide snapshot
- if no valid fresh snapshot exists, set `market_fit = 0.5` and flag `missing_market_fit = true`

## Partial-Data Policy

- Missing identity or missing full RIASEC profile: exclude the occupation from ranking
- Missing work-fit artifact: keep the occupation rankable with neutral `work_fit = 0.5`
- Missing market snapshot: keep the occupation rankable with neutral `market_fit = 0.5`
- Every neutral fallback must be exposed in metadata

## Overall Score

Formula:

`overall_score = round((interest_fit * 0.60) + (work_fit * 0.20) + (market_fit * 0.20), 4)`

Tie-break order for deterministic sorting:
1. `overall_score` descending
2. `interest_fit` descending
3. `onet_soc_code` ascending

## Required Output Fields

Each ranked result must return:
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
- optional missing-data or edge-case flags

## Versioning

For deterministic v1, use explicit version fields rather than implicit code assumptions:
- `scoring_formula_version`
- `interest_profile_version`
- `workfit_mapping_version`
- `market_snapshot_version`

Tests should treat version propagation as part of the contract, not as optional metadata.
