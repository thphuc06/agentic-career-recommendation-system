# Career DNA Vietnam Docs

This `docs/` tree is the canonical planning and architecture record for Career DNA Vietnam.

Current planning baseline:
- launch wedge: `grade-12 students choosing majors`
- market: `Vietnam-first`
- delivery: `B2C first`
- deterministic baseline: `occupation-first`
- ranking weights: `interest 60 / work-fit 20 / market 20`
- major mapping: `post-v1 only`
- agent boundary: `not in the deterministic critical path`

Read in this order:

1. [index.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/index.md)
2. [decisions/adr-occupation-first-deterministic-v1.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/decisions/adr-occupation-first-deterministic-v1.md)
3. [architecture/occupation-scoring-contract.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/architecture/occupation-scoring-contract.md)
4. [product/mvp-scope.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/product/mvp-scope.md)
5. [tech-stack.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/tech-stack.md)
6. [project-plan.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/project-plan.md)
7. [business/market-opportunity.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/business/market-opportunity.md)
8. [architecture/subsystem-options.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/architecture/subsystem-options.md)
9. [agent-architecture.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/agent-architecture.md)
10. [architecture/scoring-governance.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/architecture/scoring-governance.md)
11. [architecture/evaluation-strategy.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/architecture/evaluation-strategy.md)
12. [architecture/major-taxonomy-and-crosswalk.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/architecture/major-taxonomy-and-crosswalk.md)
13. [decisions/adr-001-launch-wedge-and-mvp-boundary.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/decisions/adr-001-launch-wedge-and-mvp-boundary.md)
14. [decisions/adr-002-subsystem-implementation-verdict.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/decisions/adr-002-subsystem-implementation-verdict.md)

Supporting references:
- [ai-resource-evaluation.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/ai-resource-evaluation.md)
- [subagent-tools-spec.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/subagent-tools-spec.md)
- [research-links.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/research-links.md)

Document rules:
- keep `deterministic` vs `agentic` explicit
- keep `occupation-first` vs later `major-bridge` explicit
- do not silently reopen major mapping in deterministic v1
- do not silently reintroduce CV parsing or agentic reranking into launch MVP
