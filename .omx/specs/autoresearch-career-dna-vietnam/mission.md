# Career DNA Vietnam Autoresearch Mission

## Goal

Research and validate whether Career DNA Vietnam can ship a defensible, evidence-grounded, Vietnam-first MVP for `grade-12 students choosing majors`, while preserving a deterministic assessment and matching core in Spring Boot and a bounded agent runtime for orchestration and explanation.

## Core Questions

1. Which psychometric assessment battery is feasible, auditable, and culturally localizable for MVP?
2. What major-matching formula should exist between deterministic scoring and bounded agent reasoning?
3. How should Vietnam occupation / major taxonomy and crosswalks be modeled, especially against O*NET-style structures?
4. What market evidence strategy is feasible for Vietnam without overclaiming freshness, salary precision, or unsupported demand signals?
5. What should the deferred / later-phase CV parsing strategy be, given that CV ingestion is out of launch MVP?
6. Which Vietnamese NLP stack is actually needed versus optional, across retrieval, classification, entity extraction, and multilingual support?
7. What tool and trust boundaries should separate Spring Boot from the agent runtime?

## Required Deliverable Shape

Write a final report to:

`./.omx/specs/autoresearch-career-dna-vietnam/outputs/final-report.md`

The final report must contain these sections:

- Psychometric Assessment Feasibility
- Career Matching Formula
- Vietnam Occupation Taxonomy / Crosswalk
- Market Evidence Strategy
- CV Parsing Strategy
- Vietnamese NLP Stack
- Spring-Agent Tool Boundaries
- Deterministic vs Agentic Boundary
- Production-ready vs Research-only
- Recommendations
- Open Risks
- Sources

## Locked Boundaries From Prior Product Clarification

- Launch wedge remains `grade-12 students choosing majors`
- Primary decision remains `choose major`
- School linkage is secondary
- Company / employer linkage is later-phase
- Deterministic assessment core remains in Spring Boot
- Agent runtime must not become free-form psychometric truth
- Market evidence should support recommendations at a moderate level, not dominate them
- `IQ / logical reasoning` is optional side signal only
- CV parsing is not part of launch MVP
- B2C comes before B2B

## Research Expectations

- Separate every recommendation into:
  - production-ready now
  - research-only
  - deferred / later-phase
- Make all assumptions explicit
- Prefer official and auditable sources over synthetic or weak public resources
- Challenge the current plan where needed, but do not silently overwrite locked boundaries
- When recommending a formula or architecture change, explain:
  - why
  - what it improves
  - what risk it introduces

## Special Note on CV Parsing

Research CV parsing strategy, but treat it as `deferred / later-phase` by default. Do not reintroduce it into launch MVP unless explicitly justified as a future option with clear tradeoffs.
