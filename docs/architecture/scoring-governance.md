# Scoring Governance

## Purpose

This document defines how Career DNA Vietnam should handle psychometric and fit scoring when the MVP includes both a deterministic baseline and a bounded model-scoring lane.

## Why This Exists

The project no longer fits a purely deterministic-only description.

Current intended direction:
- deterministic baseline remains mandatory
- bounded model scoring may participate in MVP production at `POC-production` maturity
- later hardening should move to `evaluation-level`

That requires governance. Otherwise the system will either:
- quietly let the model become truth without controls, or
- claim deterministic safety while actually behaving differently

## Scoring Lanes

### 1. Deterministic baseline scorer

Owner:
- Spring Boot

Responsibilities:
- item-bank management
- scoring key application
- normalization
- versioning
- baseline snapshot generation

Primary artifact:
- `deterministic_assessment_snapshot`

### 2. Model scoring lane

Owner:
- bounded model scoring service or agent runtime lane

Responsibilities:
- consume structured responses or bounded derived features
- infer model-based psychometric or fit enrichments
- produce confidence-aware outputs

Primary artifact:
- `model_scoring_snapshot`

### 3. Arbitration layer

Owner:
- Spring Boot decision logic

Responsibilities:
- compare baseline vs model
- compute deltas
- apply fallback rules
- decide what becomes visible in the final recommendation

Primary artifact:
- `scoring_arbitration_verdict`

## Required Artifacts

### `deterministic_assessment_snapshot`

Must include:
- assessment version
- item bank version
- scoring version
- normalized scores
- completeness markers

### `model_scoring_snapshot`

Must include:
- model name
- model version
- training or fine-tune lineage reference
- confidence per dimension
- rationale anchors
- locale/translation context
- timestamp

### `scoring_diff`

Must include:
- dimension-by-dimension delta
- aggregate disagreement indicator
- thresholds crossed

### `scoring_arbitration_verdict`

Must include:
- winner or combination mode
- fallback reason if the model is suppressed
- visibility policy for end-user output
- operator/audit notes

## Arbitration Policy

The MVP should not use unconstrained agent preference as the arbitration owner.

Recommended rule:
1. deterministic baseline is always produced
2. model scoring is optional but, when enabled, always logged separately
3. if disagreement is below threshold:
   - allow blended or model-enriched interpretation
4. if disagreement is above threshold:
   - fallback to deterministic baseline
   - mark the case for evaluation review

## Maturity Labels

### `POC-production`

Allowed in MVP when:
- model scoring is bounded
- deterministic baseline exists
- disagreement is logged
- fallback policy exists
- claims are framed as guidance

### `Evaluation-level`

Required before promoting the model lane from POC status. Should include:
- holdout evaluation
- localization evaluation
- calibration checks
- drift monitoring
- documented failure cases

### `Psychometric-grade`

Not required for MVP and should not be implied by current docs.

## Non-goals

- pretending model scoring is already psychometric-grade
- allowing free-form chat alone to become the scoring source of truth
- hiding disagreement between model and deterministic baseline

## Implementation Implication

If docs and services do not define the four artifacts above, the scoring design is not implementation-safe.
