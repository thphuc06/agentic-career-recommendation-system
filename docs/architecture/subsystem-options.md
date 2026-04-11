# Subsystem Implementation Options

> Migration note: this option set predates the occupation-first deterministic v1 contract. Where it still assumes `major-fit` as the primary ranked object, defer to `docs/decisions/adr-occupation-first-deterministic-v1.md` and `docs/architecture/occupation-scoring-contract.md`.

This document compares realistic implementation directions for the main Career DNA Vietnam subsystems without assuming the current architecture is final.

## Decision Drivers

- trust and auditability
- fit with `grade-12 major-selection MVP`
- operational simplicity for a small team
- migration cost if the product succeeds

## 1. Assessment Engine

### Option A: Deterministic baseline module inside Spring Boot

Strengths:
- easiest to audit and version
- cleanest ownership of scoring truth
- good fit for fixed item banks and scoring metadata

Weaknesses:
- less flexible for adaptive UX
- can become dense if not kept table-driven

### Option B: Dedicated scoring service

Strengths:
- stronger isolation and compliance boundary
- easier future reuse if the system becomes multi-product

Weaknesses:
- too much distributed overhead for current scale
- adds release coordination too early

### Option C: Bounded model scoring lane

Strengths:
- captures the agentic scoring direction the product now wants
- allows experimentation beyond purely rules-based scoring

Weaknesses:
- requires explicit governance and fallback rules
- easy to oversell as mature psychometric truth too early
- quality depends heavily on data lineage and evaluation discipline

### Verdict

- MVP: Option A + Option C together as a dual-track model
- Postpone: Option B
- Reject now: free-form unconstrained scoring outside these two lanes

Invalidation rationale:
- Rejecting model scoring entirely would now conflict with the intended product direction.
- The real thing to reject is unconstrained or poorly governed model scoring.
- Option B is only worth it once one bounded context is no longer enough.

## 2. Role-Fit Engine

### Option A: Table-driven deterministic major-fit engine

Strengths:
- explicit weights and components
- easy to test
- explainability is natural

Weaknesses:
- feels rigid if weights are poorly tuned

### Option B: Hybrid rerank after deterministic major shortlist

Strengths:
- better narrative flexibility
- can recover from obviously awkward shortlist ordering

Weaknesses:
- requires explicit guardrails and audit trail
- easy to let the agent silently become the ranking truth

### Option C: Model-first ranking

Strengths:
- stronger long-term adaptation if good labels exist

Weaknesses:
- current product lacks clean feedback labels
- likely to create false precision

### Verdict

- MVP: Option A
- Postpone: Option B
- Reject now: Option C

Invalidation rationale:
- Option C is unjustified before the system has enough real downstream outcome data.
- Option B should wait until rerank boundaries are explicitly defined.

## 3. Retrieval Layer

### Option A: Curated metadata-first retrieval

Strengths:
- simple and controllable
- source governance stays clear
- easy to keep evidence date-stamped

Weaknesses:
- semantic recall can be weak for EN-VI corpora
- user-facing search quality may feel shallow over time

### Option B: Metadata-first retrieval behind an abstraction with optional semantic path

Strengths:
- keeps MVP simple
- preserves a migration path to embeddings without rewriting the whole surface

Weaknesses:
- requires slightly more upfront discipline in API design

### Option C: Managed RAG first

Strengths:
- faster path to richer retrieval features
- less custom infra than building a full hybrid stack

Weaknesses:
- lock-in
- less transparent tuning
- can overfit architecture to managed platform assumptions too early

### Option D: Custom hybrid retrieval stack from day one

Strengths:
- maximum control

Weaknesses:
- high infra and tuning burden
- overbuild risk for launch wedge

### Verdict

- MVP: Option B, operating initially in metadata-first mode
- Postpone: Option C or D
- Reject now: Option A as a terminal architecture, and reject D for MVP

Invalidation rationale:
- `metadata-only forever` underestimates future bilingual recall needs.
- custom hybrid stack is too expensive before the product proves retrieval is the bottleneck.

## 4. CV Parsing

### Option A: Out of MVP

Strengths:
- aligned with current launch wedge
- avoids dragging scope back to grads/switchers

Weaknesses:
- loses a later personalization signal

### Option B: Local text extraction only

Strengths:
- low-cost stepping stone
- useful for later switcher or portfolio flows

Weaknesses:
- still adds ingestion surface and quality edge cases

### Option C: Full parser with OCR/Textract fallback

Strengths:
- strong resume-heavy personalization path

Weaknesses:
- expensive and irrelevant for current wedge
- adds document ops and quality complexity

### Verdict

- MVP: Option A
- Postpone: Option B, then C
- Reject now: Option C

Invalidation rationale:
- Option C solves a later-segment problem, not the current launch problem.

## 5. Vietnamese NLP

### Option A: No dedicated NLP lane at launch

Strengths:
- simplest operations
- lets curated taxonomy and prompt design prove whether they are enough

Weaknesses:
- can leave retrieval and FAQ quality weaker than ideal

### Option B: Targeted NLP lane for embeddings/classification/NER

Strengths:
- focused gains without building a whole model platform
- good fit for PhoBERT or multilingual-e5 style usage

Weaknesses:
- still adds model eval and deployment overhead

### Option C: Full self-hosted Vietnamese NLP stack

Strengths:
- maximum control over retrieval and language tasks

Weaknesses:
- large ops and evaluation burden
- not justified yet

### Verdict

- MVP: Option A
- Postpone: Option B
- Reject now: Option C

Invalidation rationale:
- a full NLP stack is premature before curated retrieval and prompt framing have been proven insufficient.

## 6. Orchestration Runtime

### Option A: Spring-first orchestration

Strengths:
- fewer moving parts
- easier operational picture
- domain truth and orchestration stay in one runtime

Weaknesses:
- prompt/tool iteration becomes slower
- domain code can accumulate agent orchestration complexity

### Option B: Thin Python graph runtime

Strengths:
- better iteration speed for explanation and roadmap logic
- clearer separation of domain truth vs orchestration

Weaknesses:
- extra runtime
- cross-service contracts become mandatory
- more observability work

### Option C: Serverless-heavy orchestration

Strengths:
- elasticity and event-native composition

Weaknesses:
- fragmented debugging
- state and tracing complexity too early

### Verdict

- MVP baseline: Option A if advisory logic remains bounded
- Conditional upgrade path: Option B if explanation/roadmap iteration becomes the real moat
- Postpone: Option C

Invalidation rationale:
- Option B should not be chosen only because the current docs like Python/Strands.
- Option C is not justified by the current launch wedge.

## MVP Summary

Recommended now:
- assessment engine: deterministic Spring baseline plus bounded model scoring lane
- major-fit engine: deterministic table-driven engine
- retrieval: abstraction-first, metadata-first runtime
- CV parsing: out of MVP
- Vietnamese NLP: no dedicated lane at launch
- orchestration: stay simple first, split later only if model scoring and synthesis prove they deserve runtime independence
