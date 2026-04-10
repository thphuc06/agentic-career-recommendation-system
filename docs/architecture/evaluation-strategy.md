# Evaluation Strategy

## Purpose

This document defines how Career DNA Vietnam should evaluate the quality of model-assisted scoring and recommendation generation.

## Evaluation Levels

### Level 1: POC-production

Allowed for MVP when:
- deterministic baseline exists
- model scoring is bounded
- recommendation QA exists
- obvious failures can be rolled back

Questions answered:
- does it run
- does it produce interpretable outputs
- does it look useful enough to continue

### Level 2: Evaluation-level

Required after MVP if model scoring remains in production.

Questions answered:
- is it consistently better or meaningfully different than the baseline
- where does it fail
- is it calibrated enough for the domain
- is Vietnamese localization good enough

## Required Evaluation Tracks

### 1. Scoring comparison track

Compare:
- deterministic baseline
- model scoring lane
- arbitration result

Metrics:
- agreement rate
- disagreement magnitude
- confidence vs outcome consistency

### 2. Recommendation track

Measure:
- usefulness
- explanation clarity
- market evidence quality
- roadmap practicality

### 3. Safety and policy track

Measure:
- unsupported claims
- harmful framing
- overconfident psychometric language
- citation failures

## Suggested Sources And Patterns

Relevant official references:
- Strands evaluation guide:
  - https://strandsagents.com/latest/documentation/docs/user-guide/observability-evaluation/evaluation/
- Strands evaluators:
  - https://strandsagents.com/latest/documentation/docs/user-guide/evals-sdk/evaluators/

These should be used to inspire:
- repeatable test cases
- baseline comparison
- interaction and tool-use evaluation

## Minimum MVP Requirements

- define a holdout set
- define a Vietnamese localization set
- define comparison runs against deterministic baseline
- store model/version lineage in outputs
- define rollback conditions

## Non-goals

- claiming psychometric-grade validation in MVP
- relying only on “looks reasonable” demos
- promoting model scoring without baseline comparison
