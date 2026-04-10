# Career DNA Vietnam Implementation Options

## Scope

Compare realistic implementation directions for:

- assessment engine
- role-fit engine
- retrieval layer
- CV parsing
- Vietnamese NLP
- orchestration runtime

Context sources:

- `./.omx/specs/deep-interview-career-dna-vietnam-mvp.md`
- `./docs/project-plan.md`
- `./docs/tech-stack.md`
- `./docs/agent-architecture.md`
- `./docs/subagent-tools-spec.md`

## Principles

1. Keep psychometric scoring deterministic, auditable, and versioned.
2. Let explanation be flexible, but keep ranking truth bounded.
3. Optimize for grade-12 major-selection MVP, not the older graduate/switcher-heavy scope.
4. Prefer smaller reversible systems now; postpone complexity that mainly serves later phases.
5. Separate production-ready choices from research-only lanes explicitly.

## Decision Drivers

1. Trust and explainability for a sensitive, youth-facing recommendation product.
2. MVP fit for `major selection`, not full career platform breadth.
3. Operational simplicity relative to expected early traffic and team size.

## Consensus Recommendation

| Subsystem | MVP choice | Postpone |
| --- | --- | --- |
| Assessment engine | Spring-owned deterministic scoring service with versioned item banks | Dedicated scoring microservice or adaptive/LLM scoring |
| Role-fit engine | Spring rules-and-weights engine with explicit component scores and bounded rerank later | ML ranking or LLM-first ranking |
| Retrieval layer | Curated evidence store with metadata-first retrieval and optional lightweight embedding search | Full managed RAG stack or deep hybrid search platform |
| CV parsing | Out of MVP | Local parser + OCR fallback pipeline |
| Vietnamese NLP | No dedicated NLP service at launch; add only targeted embeddings/classification if evidence says needed | Full self-hosted VN NLP platform |
| Orchestration runtime | Thin separate Python orchestration runtime with explicit graph only if explanation layer needs fast iteration; otherwise start Spring-first | Serverless orchestration or unconstrained multi-agent runtime |

## Invalidation Rationale

- Reject LLM psychometric scoring because it weakens auditability and trust.
- Reject ML-first role-fit because launch lacks validated labels and would create false precision.
- Reject full Bedrock/AgentCore-heavy RAG as default MVP assumption because retrieval is supportive, not dominant.
- Reject CV parsing in launch MVP because the chosen segment does not need it and it adds ingestion and OCR complexity for little decision value.
- Reject full Vietnamese NLP stack at launch because it front-loads infra before there is clear evidence that curated taxonomy + prompt/rubric quality is insufficient.
- Reject serverless orchestration by default because it increases debugging and state-management complexity before the agent layer proves its value.

## Residual Questions

- Exact rerank guardrail for hybrid role-fit.
- Whether retrieval should start metadata-only or metadata + embeddings from day one.
- Whether Python orchestration is justified at launch or after first iteration of narrative quality testing.
