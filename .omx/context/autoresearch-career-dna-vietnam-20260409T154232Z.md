## Task Statement

Prepare an `omx autoresearch` mission for Career DNA Vietnam.

## Desired Outcome

Produce a launch-ready research mission package focused on:
- psychometric assessment feasibility for MVP
- career matching formula
- Vietnam occupation taxonomy / crosswalk
- market evidence strategy
- CV parsing strategy
- Vietnamese NLP stack
- tool boundaries between Spring Boot and agent runtime

## Stated Solution

Use the current Career DNA Vietnam product direction and prior deep-interview artifact as the source brief, then clarify missing autoresearch inputs needed for a mission/evaluator bundle.

## Probable Intent Hypothesis

The user wants a structured research lane that can validate the architecture and methodology before planning or implementation hardens around weak assumptions.

## Known Facts / Evidence

- Prior deep-interview artifact exists:
  - `.omx/specs/deep-interview-career-dna-vietnam-mvp.md`
- Locked product boundaries from prior interview:
  - launch wedge is grade-12 students choosing majors
  - deterministic Spring-owned assessment core
  - agent runtime for bounded explanation/orchestration
  - market evidence is moderate/supportive
  - CV ingestion is out of MVP
  - B2C first
- Docs already cover:
  - project plan
  - tech stack
  - agent architecture
  - subagent tools spec
  - AI resource evaluation

## Constraints

- This lane must produce autoresearch artifacts, not implementation
- Mission must preserve deterministic-vs-agentic and production-vs-research boundaries
- Launch-readiness depends on evaluator clarity

## Unknowns / Open Questions

- Exact evaluator command or evaluator style for autoresearch
- Keep policy for artifacts
- Whether the user wants launch-ready now vs a refine-further draft
- How broad the research mission should be relative to the already-locked MVP scope

## Decision-Boundary Unknowns

- Whether autoresearch should optimize for architecture confidence, dataset confidence, or both equally
- Whether unresolved chatbot/rerank/source-hierarchy items should be included as mandatory research questions

## Likely Codebase Touchpoints

- `.omx/specs/deep-interview-career-dna-vietnam-mvp.md`
- `docs/project-plan.md`
- `docs/tech-stack.md`
- `docs/agent-architecture.md`
- `docs/subagent-tools-spec.md`
- `docs/ai-resource-evaluation.md`
