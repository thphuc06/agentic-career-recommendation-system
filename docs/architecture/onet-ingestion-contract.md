# O*NET Excel Ingestion Contract

## Overview
This document defines the contract for transforming the 3 raw O*NET Excel source files into versioned, runtime-ready YAML artifacts.

## Source Files

| File | Purpose | Key Columns |
|---|---|---|
| `Occupation Data.xlsx` | Occupation catalog | `O*NET-SOC Code`, `Title`, `Description` |
| `Interests.xlsx` | RIASEC interest profiles | `O*NET-SOC Code`, `Element Name`, `Scale ID`, `Data Value` |
| `Work Styles.xlsx` | Work-style profiles | `O*NET-SOC Code`, `Element Name`, `Scale ID`, `Data Value` |

## Generated Artifacts

| Artifact | Source | Output Path |
|---|---|---|
| `occupation_catalog.yaml` | `Occupation Data.xlsx` | `data/generated/occupation_catalog.yaml` |
| `occupation_interest_profiles.yaml` | `Interests.xlsx` | `data/generated/occupation_interest_profiles.yaml` |
| `occupation_workstyles_raw.yaml` | `Work Styles.xlsx` | `data/generated/occupation_workstyles_raw.yaml` |
| `occupation_workfit_profiles.yaml` | Derived from workstyles + mapping | `data/generated/occupation_workfit_profiles.yaml` |

---

## Contract 1: Occupation Data.xlsx

### Rules
- Read all rows from the single sheet `Occupation Data`.
- Columns: `O*NET-SOC Code` → `onet_soc_code`, `Title` → `title`, `Description` → `description`.
- No deduplication expected (codes are unique).
- All rows are included — no filtering.

### Generated Schema
```yaml
identity_version: "onet-generated-YYYY.MM.DD-v1"
source_file: "Occupation Data.xlsx"
generated_at: "2026-04-11T..."
transform_version: "v1"
occupations:
  - onet_soc_code: "15-1252.00"
    title: "Software Developers"
    description: "..."
    related_role_families: []
```

---

## Contract 2: Interests.xlsx

### Scale Policy
| Scale ID | Meaning | Usage |
|---|---|---|
| `OI` | Occupational Interest (numeric 0-9) | **Used for numeric RIASEC ranking** |
| `IH` | Interest High-Point (categorical rank 1-6) | **Preserved only as optional explanation metadata**, NOT used in scoring |

### RIASEC Dimension Mapping
| Element Name (O*NET) | RIASEC Dimension |
|---|---|
| Realistic | R |
| Investigative | I |
| Artistic | A |
| Social | S |
| Enterprising | E |
| Conventional | C |

### Rules
1. Filter to `Scale ID = OI` only for numeric profile construction.
2. Pivot `Element Name` into 6 RIASEC dimensions using the mapping above.
3. O*NET OI values range 0-9. Normalize to 0-1 via: `normalized = raw_value / 9.0`.
4. IH rows are excluded from numeric profiles but stored separately as `interest_high_points` metadata.

### Duplicate/Missing Policy
- Each occupation should have exactly 6 OI rows (one per RIASEC dimension).
- If fewer than 6 OI rows exist for a code, fill missing dimensions with `0.0`.
- If duplicate rows exist (same code + same element), take the latest by `Date` column.

### Generated Schema
```yaml
interest_profile_version: "onet-generated-YYYY.MM.DD-v1"
source_file: "Interests.xlsx"
generated_at: "2026-04-11T..."
transform_version: "v1"
normalization_policy: "divide_by_9"
similarity_metric: "pearson-correlation-normalized-v1"
entries:
  - onet_soc_code: "15-1252.00"
    interest_profile: {R: 0.72, I: 0.88, A: 0.34, S: 0.26, E: 0.38, C: 0.58}
    interest_high_points: {first: "E", second: "C"}  # from IH, optional metadata
```

---

## Contract 3: Work Styles.xlsx

### Scale Policy
| Scale ID | Meaning | Usage |
|---|---|---|
| `WI` | Work Styles Impact (numeric ~0-5) | **Used as numeric work-style source** |
| `DR` | Distinctiveness Rank (integer rank) | **Preserved only as explanation/salience metadata**, NOT used in fit magnitude |

### Rules
1. Filter to `Scale ID = WI` for numeric profile construction.
2. DR rows are excluded from numeric profiles but stored separately as `distinctiveness_ranks` metadata.
3. Normalize WI values to 0-1 per occupation: `normalized = (raw - min) / (max - min)` across all occupations for that element.
4. All 21 work-style elements are preserved in the raw artifact.

### Distinctiveness Rank (DR)
- Stored separately per occupation as metadata.
- Lower rank = more distinctive for that occupation.
- Not used in numeric fit computation.

### Generated Schema (raw)
```yaml
workstyles_source_version: "onet-generated-YYYY.MM.DD-v1"
source_file: "Work Styles.xlsx"
generated_at: "2026-04-11T..."
transform_version: "v1"
normalization_policy: "min-max-across-occupations"
entries:
  - onet_soc_code: "15-1252.00"
    work_style_scores:
      Innovation: 0.67
      Achievement Orientation: 0.82
      # ... all 21 elements, normalized 0-1
    distinctiveness_ranks:
      Innovation: 7
      # ... optional DR metadata
```

---

## Join Policy

Rankable occupations = `Occupation Data` **inner join** `Interests` (must have both catalog entry and interest profile).

`Work Styles` = **left join** (occupations without work-style profiles get `work_fit = 0.5`).

`Market` = **left join** (occupations without market evidence get `market_fit = 0.5`).

---

## Fallback Policy

| Missing Data | Fallback |
|---|---|
| No work-style derived profile for occupation | `work_fit = 0.5` |
| No market evidence for occupation | `market_fit = 0.5` |
| Missing RIASEC dimension in interest profile | Fill with `0.0` before normalization |

---

## Versioning / Provenance

Every generated artifact carries:
- `source_file`: name of the source Excel file
- `generated_at`: ISO 8601 timestamp
- `transform_version`: e.g. `"v1"`
- `<artifact>_version`: e.g. `interest_profile_version`, `workstyles_source_version`

---

## Work-Style to Big Five Translation

See separate document: `docs/architecture/workstyle-to-big5-contract.md`

---

## EQ Decision

EQ-style SJT remains as an internal assessment instrument.
- EQ is **not** derived from O*NET Work Styles data.
- EQ profiles in the workfit fixture remain as hand-authored or separately sourced artifacts.
- EQ contributes to `work_fit` computation alongside Big Five with a configurable weight (current: `WORKFIT_EQ_WEIGHT = 0.2`).
