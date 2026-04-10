# Career DNA Vietnam Consensus Architecture Options

## Principles

1. Deterministic scoring and deterministic fit truth come before agentic explanation.
2. Optimize for the actual launch wedge: `grade-12 / major-selection B2C MVP`.
3. Retrieval supports evidence and trust; it must not become recommendation truth.
4. Postpone complexity that mainly serves later-phase users or future org structure.
5. Every rejected path needs invalidation logic, not only preference language.

## Decision Drivers

1. Trust, auditability, and explainability for a youth-facing guidance product.
2. Scope fit for the current MVP rather than the older grads/switchers plan.
3. Operational simplicity relative to a small team and uncertain data maturity.

## Options by Subsystem

### 1. Assessment Engine

Option A: Deterministic Spring module, table-driven and versioned  
Option B: Dedicated scoring service / microservice  
Option C: LLM-assisted adaptive scoring

Recommendation:
- MVP: `Option A`
- Postpone: `Option B`
- Reject now: `Option C`

Tradeoffs:
- A gives maximum auditability and lowest integration risk.
- B gives cleaner ownership and future compliance isolation, but is premature for current scale.
- C improves conversational flexibility, but breaks psychometric trust and reproducibility.

Invalidation rationale:
- Reject C because free-form or adaptive scoring conflicts directly with the locked deterministic boundary.
- Reject B for MVP because the current wedge does not justify a separate deployment/release cadence for scoring.

### 2. Role-Fit Engine

Option A: Hardcoded weighted rules in Spring  
Option B: Table-driven deterministic rules engine in Spring  
Option C: ML ranking / learning-to-rank  
Option D: Hybrid bounded rerank after deterministic shortlist

Recommendation:
- MVP: `Option B`
- Postpone: `Option D`
- Reject now: `Option A`, `Option C`

Tradeoffs:
- B is explainable and still tunable without redeploying logic every time.
- D may improve narrative usefulness later, but only if guardrails are explicit.
- A is simple, but too brittle once the team needs to adjust weights or fit components.
- C may become attractive later, but current product lacks clean labels and stable feedback loops.

Invalidation rationale:
- Reject A because implementation simplicity now becomes iteration tax later.
- Reject C because it would create false precision without validated outcomes.
- Postpone D until the team defines exact rerank boundaries, audit trails, and override rules.

### 3. Retrieval Layer

Option A: Curated metadata-first retrieval, keyword/filter driven  
Option B: Metadata-first retrieval behind an interface that can add lightweight vector search later  
Option C: Managed RAG first (Bedrock Knowledge Bases)  
Option D: Custom hybrid retrieval stack from day one

Recommendation:
- MVP: `Option B`, implemented initially in metadata-first mode
- Postpone: `Option C`, `Option D`
- Reject now: `Option A` as a terminal architecture, not as an initial runtime mode

Tradeoffs:
- B keeps MVP small while preserving a migration path if bilingual semantic recall becomes weak.
- C is faster to operationalize if AWS-first remains strong, but adds lock-in and retrieval opacity early.
- D offers maximum control, but overbuilds a layer that is not yet the main moat.
- A is fine as an initial operating mode, but too rigid as a final design assumption.

Invalidation rationale:
- Reject A as the long-term answer because evidence search may need semantic augmentation once corpus and bilingual usage grow.
- Postpone C because managed RAG should be earned by evidence that simple metadata retrieval is not enough.
- Reject D for MVP because retrieval is supportive, not the first-order differentiator.

### 4. CV Parsing

Option A: Out of MVP  
Option B: Local text extraction only  
Option C: Full parser + Textract fallback

Recommendation:
- MVP: `Option A`
- Postpone: `Option B`, then `Option C`
- Reject now: `Option C`

Tradeoffs:
- A keeps the launch wedge aligned to grade-12 decision support.
- B may become useful in later student or switcher flows.
- C is valuable for resume-heavy workflows, but that is not this launch wedge.

Invalidation rationale:
- Reject C because it drags the system back into the older graduate/switcher scope and adds ingestion cost without solving the MVP decision problem.

### 5. Vietnamese NLP

Option A: No dedicated NLP service at launch; rely on curated taxonomy, deterministic mappings, and general LLM usage  
Option B: Targeted embeddings/classification only when needed  
Option C: Full dedicated Vietnamese NLP service / stack

Recommendation:
- MVP: `Option A`
- Postpone: `Option B`
- Reject now: `Option C`

Tradeoffs:
- A minimizes infra and lets the team validate whether taxonomy and prompt quality already solve enough of the problem.
- B is the right next move when retrieval or FAQ quality shows real bilingual/semantic gaps.
- C gives maximum control, but commits too early to infra and model-eval burden.

Invalidation rationale:
- Reject C because it front-loads model ops before there is evidence that lighter mechanisms fail.
- Postpone B rather than reject it because targeted embeddings/classification may become necessary sooner than CV parsing or B2B work.

### 6. Orchestration Runtime

Option A: Spring-first orchestration, with prompt/tool orchestration still inside Java boundaries  
Option B: Thin Python runtime with explicit graph, used only for bounded explanation/orchestration  
Option C: Serverless-heavy orchestration (Step Functions / Lambda-first)

Recommendation:
- MVP default: `Option A` if explanation complexity remains modest
- Conditional upgrade path: `Option B` when explanation iteration speed becomes a proven bottleneck or differentiator
- Postpone: `Option C`

Tradeoffs:
- A minimizes moving parts and best matches the current narrow launch wedge.
- B gives cleaner agent experimentation and faster prompt/tool iteration, but adds another runtime and cross-service contracts.
- C offers nice cloud-native decomposition, but increases state/debug burden too early.

Invalidation rationale:
- Reject assuming B is the automatic MVP choice just because the current docs prefer it.
- Reject C because the current product does not need serverless orchestration complexity.
- Do not reject B permanently; keep it as the first expansion path if advisory iteration truly becomes the moat.

## Final Consensus

### MVP Now

- Assessment engine: deterministic, versioned, table-driven module in Spring
- Role-fit engine: table-driven deterministic rules engine in Spring with explicit fit components
- Retrieval layer: metadata-first curated retrieval behind an abstraction that can later add vectors
- CV parsing: out of MVP
- Vietnamese NLP: no dedicated NLP runtime at launch
- Orchestration runtime: Spring-first by default; do not split to Python on day 1 unless explanation iteration is already the main bottleneck

### Postpone

- Agent-bounded rerank
- Vector / managed RAG escalation
- CV parsing local path, then Textract
- Dedicated Vietnamese NLP lane
- Python runtime split if launch execution proves it is needed
- Serverless-heavy orchestration

### Research-only / Later

- ML-first ranking
- Text-inferred psychometric scoring
- Full hybrid search infra
- B2B-specific fit workflows

## Consequences

- This plan is more conservative than the current docs' preferred two-runtime direction.
- It reduces launch complexity, but preserves migration hooks for retrieval and orchestration.
- It explicitly treats current architecture docs as one strong option, not a final answer.
