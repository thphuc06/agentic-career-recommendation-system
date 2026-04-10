## Metadata

- Profile: `standard`
- Rounds: `12`
- Final ambiguity: `0.145`
- Threshold: `0.20`
- Context type: `brownfield`
- Interview ID: `feb251ff-3832-4057-a50a-8bc3d3dbfd88`
- Context snapshot: [career-dna-vietnam-mvp-20260409T151653Z.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/.omx/context/career-dna-vietnam-mvp-20260409T151653Z.md)
- Transcript: [career-dna-vietnam-mvp-20260409T151653Z.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/.omx/interviews/career-dna-vietnam-mvp-20260409T151653Z.md)
- Residual-risk status: `yes`
- Residual-risk reason: `standard-profile hard cap reached before chatbot boundary, explicit rerank guardrails, and market source hierarchy were fully resolved`

## Clarity Breakdown

| Dimension | Score | Notes |
| --- | --- | --- |
| Intent | 0.76 | Launch intent is to reduce wrong-major decisions before university admissions |
| Outcome | 0.80 | Primary output is major choice guidance; school linkage is secondary |
| Scope | 0.89 | MVP narrowed significantly toward grade-12 B2C flow |
| Constraints | 0.93 | Deterministic vs agentic boundaries are mostly clear |
| Success | 0.72 | Good direction, but exact acceptance metrics still need planning detail |
| Context | 0.90 | Brownfield docs were reviewed and conflicts identified |

## Intent

Build a Vietnam-first career recommendation product that helps grade-12 students choose a fitting university major before admissions, using a deterministic assessment core plus bounded agentic explanation and roadmap support.

## Desired Outcome

The launch MVP should help a student answer:

- which major clusters fit me best
- why those majors fit me
- what those majors are broadly connected to in the Vietnam market
- what next steps I should take after receiving the recommendation

The product should not try to be a full admissions, tutoring, or employment platform in the first launch.

## In Scope

- Launch wedge: `grade-12 / pre-university students choosing majors`
- Primary decision target: `choose major`
- Secondary output: optional linkage from major groups to relevant schools/programs
- Assessment core:
  - `RIASEC`
  - `Big Five`
  - `EQ-style SJT`
  - skill/activity inventory or other stated signals appropriate for this audience
- `IQ / logical reasoning` only as an optional side signal
- Deterministic Spring-owned scoring and component scoring
- Agentic explanation layer for:
  - explanation of shortlisted majors
  - evidence-backed narrative
  - roadmap / next steps
- Market evidence at a `moderate` level:
  - broad Vietnam demand/trend/salary context
  - not the dominant driver of major recommendation
- B2C launch focus

## Out of Scope / Non-goals

- Not a tutoring or teaching platform
- Not a full university admissions optimizer
- Not a job board or employer-matching platform in MVP
- Not a CV-driven recommendation product in MVP
- Not a free-form LLM psychometric scoring system
- Not an IQ-first or IQ-gated product
- Not a B2B-first launch

## Deterministic vs Agentic Boundary

### Deterministic

- Spring Boot owns:
  - assessment item banks
  - scoring keys and normalization
  - scoring/version metadata
  - major-fit component scoring
  - authoritative shortlist generation
- MVP deterministic backbone remains:
  - `RIASEC`
  - `Big Five`
  - `EQ-style SJT`
  - structured skill/activity signals
- Output should be auditable, versioned, and explainable
- Deterministic core is **not** assumed to be “always perfectly correct”; its value is stable and inspectable logic

### Agentic

- Separate agent runtime may:
  - explain major-fit results
  - enrich outputs with evidence-grounded narrative
  - create roadmap / next-step guidance
  - potentially add bounded reasoning on top of shortlist logic if guardrails are later approved

## Production-ready vs Research-only

### Production-ready direction

- Deterministic assessment scoring
- Deterministic major-fit shortlist generation
- Bounded agent explanation and roadmap generation
- Vietnam-wide evidence at moderate depth
- B2C-first launch for grade-12 users

### Research-only / deferred

- CV ingestion and OCR/Textract
- B2B employer workflows
- Deep company linkage
- Strong agentic override of ranked majors
- Any text-inferred psychometric scoring
- Any unverified public dataset becoming production truth

## Decision Boundaries

### Locked

- Launch wedge: `grade-12 students choosing majors`
- Primary output: `major recommendation`
- Secondary, not primary: `school/program linkage`
- Later-phase: `company/career linkage`
- Non-goal: not a teaching system
- `IQ / logical reasoning` = optional side signal only
- Market evidence = `moderate`, supportive, Vietnam-wide, non-dominant
- CV ingestion / Textract = out of MVP
- GTM sequencing = `B2C first`, B2B later
- Engine tradeoff = `moderate flexibility`, not full agentic freedom

### Still open

- Exact chatbot role in MVP:
  - whether it exists at launch
  - if yes, whether it is only explainer/follow-up or allowed deeper advisory behavior
- Exact reranking guardrail:
  - whether agent can reorder within top-N
  - if yes, under what rule and with what audit trail
- Explicit Vietnam source hierarchy for market evidence
- Major-fit component weights and override thresholds

## Constraints

- Vietnam-first
- Multilingual VI/EN direction remains valid, but launch wedge is Vietnamese high-school context
- Evidence-grounded and explainable
- Deterministic assessment/matching core for MVP
- Public datasets/models remain bootstrap/eval/research unless explicitly promoted
- Architecture direction remains:
  - Spring Boot owns domain truth
  - Python/agent runtime owns orchestration

## Assumptions Exposed + Current Resolutions

| Assumption | Resolution |
| --- | --- |
| Best launch users are grads/switchers | Rejected for now; launch wedge changed to grade-12 users |
| Product should optimize for career path broadly | Narrowed to `choose major first` |
| IQ belongs in the core engine | Rejected; optional side signal only |
| Market evidence should strongly drive the recommendation | Rejected; only moderate/supportive use |
| CV is necessary for early personalization | Rejected for MVP |
| Deterministic core must be “always right” to be useful | Reframed; it must be auditable and bounded, not perfect |
| B2C and B2B should launch together | Rejected; B2C first |

## Brownfield Evidence vs Inference Notes

### Evidence from repo docs

- Existing docs strongly emphasized `graduates / early-career switchers`
- Existing docs already enforce:
  - deterministic scoring boundary
  - Spring-owned domain truth
  - production-vs-research separation

### New user-direction changes

- Launch wedge shifted to `grade-12 students`
- This likely requires updates later to:
  - [project-plan.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/project-plan.md)
  - [tech-stack.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/tech-stack.md)
  - [agent-architecture.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/agent-architecture.md)

### Inference

- Because the launch wedge changed, some old docs about CV ingestion, resume coaching, and B2B matching are now likely phase-later concerns rather than MVP concerns

## Technical Context Findings

- This subtree is a docs/diagrams planning workspace, not executable product code
- `AGENTS.md` makes `docs/` canonical for product/architecture truth
- `project_painpoints.md` aligns with a strong high-school guidance opportunity, even though the earlier plan centered grads/switchers
- Current architecture direction remains coherent after wedge change:
  - Spring deterministic core
  - separate agent orchestration runtime

## Testable Acceptance Criteria for Ralplan

- The planned MVP must clearly target `grade-12 students choosing majors`
- The planned MVP must define `choose major` as the primary user decision
- The plan must keep `school linkage` secondary and `company linkage` deferred
- The plan must keep deterministic scoring in Spring Boot
- The plan must keep free-form LLM psychometric scoring out of MVP
- The plan must keep `IQ / logical reasoning` as optional side signal only
- The plan must keep market evidence supportive and moderate, not dominant
- The plan must remove CV ingestion from MVP scope
- The plan must sequence `B2C first`, with B2B deferred or research-only
- The plan must explicitly separate:
  - deterministic vs agentic responsibilities
  - production-ready vs research-only components
- The plan must surface unresolved items as explicit follow-up decisions rather than silently assuming them

## Pressure-pass Findings

- Launch wedge changed materially from the repo's prior default
- Outcome was tightened from broad career guidance to `choose major first`
- Assessment scope was tightened by forcing `IQ` out of the core
- Scoring quality expectation was reframed from `always correct` to `bounded and auditable`

## Residual Risks to Carry Into Ralplan

- Chatbot role still unresolved
- Rerank guardrails still unresolved
- Vietnam market-data source hierarchy still unresolved
- Major-fit formula and weights still unresolved
- Launch-segment shift may require substantial doc realignment with prior grad/switcher-centric planning

## Recommended Handoff

- Recommended next step: `$plan --consensus --direct .omx/specs/deep-interview-career-dna-vietnam-mvp.md`
- Downstream instruction:
  - treat this spec as the requirements source of truth
  - preserve all locked boundaries above
  - do not silently reopen launch wedge, CV ingestion, or B2C/B2B sequencing unless explicitly flagged as a design challenge
