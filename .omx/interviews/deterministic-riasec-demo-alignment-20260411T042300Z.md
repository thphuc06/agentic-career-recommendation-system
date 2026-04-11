# Deep Interview Transcript: deterministic-riasec-demo-alignment

- Profile: standard
- Context type: brownfield
- Final ambiguity: 0.058
- Threshold: 0.20
- Context snapshot: `.omx/context/deterministic-riasec-demo-alignment-20260411T035302Z.md`

## Condensed Transcript

### Round 1
- Target: scope and decision boundary
- Question: I found the current repo is major-first, but your proposed MVP is occupation-first via O*NET. For the version I should help you plan next, do you want the user-facing demo to stay major-first with occupations used only as internal matching evidence, or pivot the demo itself to occupation-first outputs first and derive majors second?
- Answer: The user asked first for a comparison of major-first vs occupation-first because O*NET occupation matching felt easier and more explicit.
- Assessment: The initial uncertainty was conceptual rather than a fixed product decision.

### Round 2
- Target: output object boundary
- Question: For the first user-facing test UI, what should the user see as the primary top result: major groups first with supporting occupations underneath, or occupations first with major groups summarized afterward?
- Answer: Compute top-K occupations first as the most feasible path; if major mapping becomes feasible, show top-K majors with top-N occupations inside each major.
- Assessment: The backend preference became occupation-first, while the UI/output boundary remained open.

### Round 3
- Target: scoring boundary
- Question: For the first demo, should RIASEC remain dominant with Big Five/OCEAN and market as secondary terms, or should all three be near-equal factors?
- Answer: RIASEC must be dominant: 60%, work-fit 20%, market 20%.
- Assessment: The first-demo deterministic ranking formula became explicit.

### Round 4
- Target: scope cap for bridge dataset
- Question: For the first demo, do you want the occupation→major bridge to cover only a small curated pilot set, or a broad/general mapping across many majors from the start?
- Answer: Broad occupation coverage is desired from the start; the user expects the RIASEC occupation CSV to support top-K over many occupations and asked whether major mapping would need to be manual.
- Assessment: Broad occupation coverage is in scope, but crosswalk feasibility emerged as the main risk.

### Round 5
- Target: bridge granularity / non-goal
- Question: For the first implementation plan, should I treat major as only broad major groups and explicitly exclude detailed university programs/majors from v1?
- Answer: Ignore major mapping entirely for the first version and focus only on occupations; major-related answers can come later through an agent/RAG layer if needed.
- Assessment: This established a strong v1 non-goal: no major mapping in the deterministic first demo.

### Round 6
- Target: strategic boundary
- Question: Should the occupation-first, no-major-mapping demo be treated as a temporary POC branch for proving the engine, or as the new baseline direction that should replace the repo's current major-first MVP narrative?
- Answer: Change the repo to occupation-first. Deterministic v1 should go occupation-first; later an agent can reason from top occupations to likely majors.
- Assessment: The strategic direction is now explicit: the repository baseline should shift to occupation-first for deterministic v1.

## Pressure-pass finding
An earlier assumption that the launch wedge should remain major-first was pressure-tested against O*NET data feasibility. The user chose to simplify the first deterministic MVP by dropping major mapping entirely rather than preserving the earlier major-first output contract.
