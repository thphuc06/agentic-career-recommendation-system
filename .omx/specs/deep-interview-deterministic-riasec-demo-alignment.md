# Deep Interview Spec: deterministic-riasec-demo-alignment

## Metadata
- Profile: standard
- Rounds: 6
- Final ambiguity: 0.058
- Threshold: 0.20
- Context type: brownfield
- Context snapshot: `.omx/context/deterministic-riasec-demo-alignment-20260411T035302Z.md`
- Transcript: `.omx/interviews/deterministic-riasec-demo-alignment-20260411T042300Z.md`

## Clarity Breakdown
| Dimension | Score |
| --- | ---: |
| Intent | 0.96 |
| Outcome | 0.95 |
| Scope | 0.95 |
| Constraints | 0.95 |
| Success Criteria | 0.88 |
| Context | 0.92 |

## Intent
Build a clearer, more feasible deterministic first demo for Career DNA by using O*NET-backed occupation matching as the core recommendation object, instead of forcing an early major-mapping layer that is currently weakly supported by data.

## Desired Outcome
Produce an implementation-ready plan for a user-facing test UI where students complete the assessment and receive top-K occupation recommendations ranked deterministically from structured signals, with no agentic AI in the critical path.

## In Scope
- Occupation-first deterministic recommendation baseline
- O*NET-backed occupation catalog keyed by O*NET-SOC code
- Structured user assessment with RIASEC as the dominant signal
- Weighted occupation ranking formula:
  - RIASEC fit = 60%
  - work-fit (Big Five/OCEAN-derived) = 20%
  - market score = 20%
- User-facing demo/test UI showing top-K occupations and supporting explanation fields
- Repo/docs direction updated from major-first baseline to occupation-first baseline for deterministic v1

## Out of Scope / Non-goals
- Major-group mapping in deterministic v1
- University program / school recommendation mapping in v1
- Agentic AI reasoning in the critical path
- Free-form LLM psychometric scoring
- Broad occupation-to-major bridge creation before the occupation-first engine is proven

## Decision Boundaries
OMX may assume the following without re-asking unless implementation evidence contradicts them:
- The first deterministic MVP should be occupation-first, not major-first
- The first ranking formula is 60/20/20 across RIASEC / work-fit / market
- Major reasoning is deferred to a later explanatory/agentic layer
- O*NET occupation data is the canonical backbone for deterministic occupation matching
- Broad O*NET occupation coverage is preferred over a small hand-curated pilot subset

## Constraints
- Must remain deterministic, auditable, and reproducible
- Must not require manual occupation-to-major mapping in v1
- Must stay aligned with the repo's documented separation between deterministic core and later agentic layer, while updating docs that still describe major-first as the launch baseline
- Current repo has no O*NET occupation data files or UI yet, only a Python FastAPI/CLI scaffold and fixture-based major taxonomy
- Network access is currently restricted in-session, so planning should assume local/data-ingestion steps may need explicit follow-up if external O*NET assets are not already present

## Testable Acceptance Criteria
1. The deterministic engine consumes structured assessment responses and produces a user profile with explicit RIASEC and work-fit components.
2. The engine loads an occupation table keyed by O*NET-SOC code and ranks occupations deterministically using the locked 60/20/20 weighting.
3. The first demo UI presents top-K occupations, not top major groups.
4. The first demo does not depend on any occupation-to-major bridge.
5. Repo planning/docs are updated so the deterministic baseline is described as occupation-first rather than major-first.
6. Any later major guidance is explicitly labeled as future work or post-v1 explanatory capability.

## Assumptions Exposed + Resolutions
- Assumption: major-first must remain the product baseline because the current docs say so.
  - Resolution: rejected for deterministic v1 because occupation-first is more feasible and better supported by O*NET.
- Assumption: a broad occupation-to-major bridge may already exist or be easy to adopt.
  - Resolution: not supported by current repo evidence; major mapping is deferred.
- Assumption: Big Five/OCEAN should wait entirely for later phases.
  - Resolution: partly rejected; work-fit stays in v1 but as a secondary 20% component.

## Pressure-pass Findings
- The earlier major-first launch framing was revisited and intentionally simplified away for the deterministic MVP.
- The bridge-table idea was challenged on feasibility; the user explicitly chose to defer it rather than accept a high-manual-curation dependency.

## Brownfield Evidence vs Inference
### Evidence
- `README.md` says the current scaffold is major-first and deterministic-first.
- `src/career_dna_poc/matching.py` currently ranks major clusters from fixture taxonomy rather than occupations.
- `data/fixtures/major_taxonomy.yaml` exists as a self-curated prototype dataset.
- `docs/architecture/major-taxonomy-and-crosswalk.md` says major-first is the current launch rule.
- `docs/research-links.md` notes that no direct official Vietnam occupation taxonomy to O*NET crosswalk was identified.

### Inference
- Shifting to occupation-first deterministic v1 will require repo doc updates to avoid plan/implementation drift.
- Major guidance can likely be layered later through explanation logic once occupation ranking is stable.

## Technical Context Findings
- Current repo shape: docs + Python POC scaffold + fixture data + tests
- Current code has API endpoints but no dedicated user test UI in the inspected tree
- Current data folder lacks O*NET occupation datasets and any occupation-major bridge artifact
- The occupation-first engine is the most data-aligned path for deterministic v1

## Recommended Handoff
### Recommended: `$ralplan`
Use the deep-interview spec as the source of truth and produce a concrete implementation plan covering:
- repo/documentation direction change from major-first to occupation-first
- required occupation data artifacts and ingestion shape
- deterministic scoring formula implementation details
- test UI scope
- validation and regression test strategy

Suggested invocation:
`$plan --consensus --direct .omx/specs/deep-interview-deterministic-riasec-demo-alignment.md`
