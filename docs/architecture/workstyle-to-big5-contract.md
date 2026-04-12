# Work-Style to Big Five Translation Contract

## Overview
This document defines the mapping from O*NET Work Styles (21 elements) to the Big Five (OCEAN) dimensions used for occupation work-fit scoring.

## Problem Statement
O*NET Work Styles are a 21-element taxonomy describing workplace behavioral requirements. Our assessment uses Big Five (OCEAN) as the user-facing personality instrument. We need an explicit, auditable mapping to compare user Big Five profiles against occupation work-style requirements.

## Mapping Strategy

### Selected Work-Style Dimensions
From the 21 O*NET work styles, we select a subset that maps defensibly to Big Five. Unmapped work styles are preserved in the raw artifact but do not contribute to Big Five comparison.

### Work Style → Big Five Mapping

| Big Five Dimension | O*NET Work Style Elements | Rationale |
|---|---|---|
| **O** (Openness) | Innovation, Intellectual Curiosity, Tolerance for Ambiguity | Captures intellectual exploration, creative thinking, and comfort with uncertainty |
| **C** (Conscientiousness) | Achievement Orientation, Dependability, Attention to Detail, Cautiousness | Captures goal-directed behavior, reliability, precision, and carefulness |
| **E** (Extraversion) | Leadership Orientation, Social Orientation, Initiative | Captures social engagement, assertiveness, and social drive |
| **A** (Agreeableness) | Cooperation, Empathy, Humility, Sincerity, Integrity | Captures interpersonal warmth, trust, prosocial orientation |
| **N** (Neuroticism, reverse) | Stress Tolerance, Self-Control, Adaptability, Optimism, Perseverance | Captures emotional stability and resilience (higher = more stable) |

### Not Mapped (preserved in raw artifact only)
- Self-Confidence (spans multiple dimensions, not cleanly attributable)

### Aggregation Method
For each Big Five dimension:
1. Collect the normalized WI scores for all mapped work-style elements.
2. Compute the **mean** of the mapped elements.
3. The result is the occupation's Big Five work-style score for that dimension.

Formula:
```
Big5_O = mean(Innovation, Intellectual_Curiosity, Tolerance_for_Ambiguity)
Big5_C = mean(Achievement_Orientation, Dependability, Attention_to_Detail, Cautiousness)
Big5_E = mean(Leadership_Orientation, Social_Orientation, Initiative)
Big5_A = mean(Cooperation, Empathy, Humility, Sincerity, Integrity)
Big5_N = mean(Stress_Tolerance, Self_Control, Adaptability, Optimism, Perseverance)
```

### Comparison Metric
- **Euclidean similarity** (same as current runtime): `1 - (distance / max_distance)`
- User Big Five scores are normalized 0-1 from assessment.
- Occupation Big Five scores are derived via the mapping above, already normalized 0-1.

### Normalization Details
- O*NET WI values are normalized via **min-max across all occupations** per element before aggregation.
- This ensures each work-style element contributes equally regardless of original scale range.

## EQ Treatment
- EQ-style SJT is **not** derived from O*NET Work Styles.
- EQ profiles remain as hand-authored or separately sourced artifacts.
- EQ contributes to `work_fit` with configurable weight (default: `0.2`).
- Big Five contributes to `work_fit` with configurable weight (default: `0.8`).

```
work_fit = (big5_fit * 0.8) + (eq_fit * 0.2)
```

## Validation
- Generated Big Five profiles should correlate reasonably with the existing fixture profiles (sanity check).
- The mapping is versioned; changing it requires a new `workfit_mapping_version`.

## Versioning
- `workfit_mapping_version`: e.g. `"onet-derived-big5-eq-v1"`
- `mapping_artifact`: reference to this contract document
- `mapping_date`: date of mapping creation
