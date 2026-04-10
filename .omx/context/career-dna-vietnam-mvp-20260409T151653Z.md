## Task Statement

Run a deep-interview clarification loop for Career DNA Vietnam and produce a handoff-ready requirements artifact for later `ralplan`.

## Desired Outcome

Clarify product essence, MVP boundary, non-goals, risks, decision boundaries, and specifically resolve the launch-segment, deterministic-vs-agentic assessment boundary, market-evidence strategy, role-fit formula boundary, CV ingestion strategy, Vietnamese chatbot role boundary, and B2C-vs-B2B sequencing.

## Stated Solution

Vietnam-first career recommendation platform with:
- deterministic assessment and role-fit core
- Spring Boot as domain backbone
- separate agent runtime for orchestration
- recommendation output containing evidence, role-fit, skill-gap, and roadmap

## Probable Intent Hypothesis

The user wants a rigorous requirements artifact that prevents drifting into a generic career app, keeps psychometric scoring trustworthy, and sets clear production-vs-research boundaries before architecture planning.

## Known Facts / Evidence

- Source-of-truth docs were read from `AGENTS.md`, `project_painpoints.md`, and `docs/*.md`.
- Product is Career DNA Vietnam, Vietnam-first and multilingual VI/EN.
- MVP assessment backbone is RIASEC + Big Five + EQ-style SJT + skill inventory.
- Spring Boot owns item banks, scoring, snapshots, role-fit, audit/versioning.
- Python/Strands owns orchestration, retrieval, explanation, roadmap, and QA.
- Public datasets/models are bootstrap/eval/research unless explicitly promoted.
- The repo subtree currently contains docs and diagrams, not executable product code.

## Constraints

- Do not implement during deep-interview.
- Deterministic scoring must stay outside free-form LLM judgment.
- Recommendation outputs must be evidence-grounded and explainable.
- Market launch is Vietnam-first.
- Production-ready and research-only boundaries must remain explicit.

## Unknowns / Open Questions

- Exact launch segment and why it wins first.
- MVP non-goals severe enough to reject now.
- Decision boundaries OMX may decide later without asking.
- Required level of market-data freshness and approved source hierarchy.
- Explicit role-fit component formula and what is deterministic vs configurable.
- CV ingestion fallback threshold for Textract.
- Vietnamese chatbot allowed vs disallowed responsibilities.
- Whether B2B is deferred, parallel, or narrow pilot only.

## Decision-Boundary Unknowns

- Which market sources are allowed in MVP production.
- Whether the first release includes chat at all or only recommendation/report flows.
- Whether B2B screening is entirely out of MVP or allowed as a parallel pilot.
- Which fit weights are fixed rules vs tunable later.

## Likely Codebase Touchpoints

- `project_painpoints.md`
- `docs/project-plan.md`
- `docs/tech-stack.md`
- `docs/agent-architecture.md`
- `docs/subagent-tools-spec.md`
- `docs/ai-resource-evaluation.md`
