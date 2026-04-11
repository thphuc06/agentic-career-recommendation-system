# ADR-002 Subsystem Implementation Verdict

## Status

Accepted with open follow-ups; deterministic ranking direction superseded in part by `adr-occupation-first-deterministic-v1`

## Decision

Use conservative MVP implementation choices for the deterministic core, and postpone complexity that mainly serves later segments or future scale.

## Chosen Directions

- assessment engine: deterministic Spring module
- occupation-fit engine: deterministic table-driven engine
- retrieval layer: metadata-first behind an abstraction
- CV parsing: out of MVP
- Vietnamese NLP: no dedicated lane at launch
- orchestration runtime: keep the baseline simple; split into a thin Python runtime only if explanation iteration becomes the moat

## Alternatives Considered

- dedicated scoring service
- hybrid rerank in MVP
- managed-RAG-first
- custom hybrid retrieval from day one
- full CV parsing with OCR/Textract
- full self-hosted Vietnamese NLP stack
- serverless-heavy orchestration

## Why Rejected Or Postponed

- too much ops complexity for current wedge
- too much trust or auditability risk
- requires data the product does not yet have
- solves a later-phase problem rather than the launch problem

## Open Follow-ups

- define bounded rerank guardrails
- define Vietnam source hierarchy for market evidence
- clarify when orchestration should split from Spring
- keep major mapping out of deterministic v1 until an explicit post-v1 bridge is approved
