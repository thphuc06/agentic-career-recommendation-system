# Career DNA Vietnam Documentation Index

## Executive View

- [project-plan.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/project-plan.md): end-to-end product and platform plan
- [business/market-opportunity.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/business/market-opportunity.md): market pain, positioning, monetization logic
- [product/mvp-scope.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/product/mvp-scope.md): launch wedge, MVP boundary, non-goals, success signals

## Architecture

- [tech-stack.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/tech-stack.md): recommended stack and boundaries
- [agent-architecture.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/agent-architecture.md): orchestration and agent topology
- [architecture/subsystem-options.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/architecture/subsystem-options.md): 2-3 implementation directions per subsystem with tradeoffs
- [architecture/system-flow.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/architecture/system-flow.md): reader-friendly flow and visualization notes
- [architecture/scoring-governance.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/architecture/scoring-governance.md): dual-track scoring boundary, arbitration, fallback, and governance
- [architecture/evaluation-strategy.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/architecture/evaluation-strategy.md): POC-level vs evaluation-level evidence plan
- [architecture/occupation-scoring-contract.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/architecture/occupation-scoring-contract.md): deterministic occupation ranking contract for v1
- [architecture/major-taxonomy-and-crosswalk.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/architecture/major-taxonomy-and-crosswalk.md): deferred post-v1 bridge planning only

## Decisions

- [decisions/adr-001-launch-wedge-and-mvp-boundary.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/decisions/adr-001-launch-wedge-and-mvp-boundary.md)
- [decisions/adr-002-subsystem-implementation-verdict.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/decisions/adr-002-subsystem-implementation-verdict.md)
- [decisions/adr-occupation-first-deterministic-v1.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/decisions/adr-occupation-first-deterministic-v1.md)

## Supporting Research

- [ai-resource-evaluation.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/ai-resource-evaluation.md)
- [subagent-tools-spec.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/subagent-tools-spec.md)
- [agentic-pattern-adoption.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/agentic-pattern-adoption.md)
- [research-links.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/research-links.md)

## Current Truth Snapshot

- Launch user: grade-12 students deciding majors before university admissions
- Primary output: ranked occupation recommendations, explanation, evidence, next-step roadmap
- Deterministic core: `occupation-first`, keyed by `onet_soc_code`
- Ranking formula: `interest_fit 0.60`, `work_fit 0.20`, `market_fit 0.20`
- Major mapping: deferred from deterministic v1
- Out of launch MVP critical path: CV parsing, B2B, heavy NLP infra, and agentic reranking
