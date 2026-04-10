# OMX Autoresearch Supervisor Instructions

Run ID: omx-specs-autoresearch-career-dna-vietnam-20260409t155801z
Mission directory: C:\HCMUS\OMX\career-dna-vietnam-platform\.omx\worktrees\autoresearch-omx-specs-autoresearch-career-dna-vietnam-20260409t155801z\.omx\specs\autoresearch-career-dna-vietnam
Mission file: C:\HCMUS\OMX\career-dna-vietnam-platform\.omx\worktrees\autoresearch-omx-specs-autoresearch-career-dna-vietnam-20260409t155801z\.omx\specs\autoresearch-career-dna-vietnam\mission.md
Sandbox file: C:\HCMUS\OMX\career-dna-vietnam-platform\.omx\worktrees\autoresearch-omx-specs-autoresearch-career-dna-vietnam-20260409t155801z\.omx\specs\autoresearch-career-dna-vietnam\sandbox.md
Mission slug: omx-specs-autoresearch-career-dna-vietnam
Iteration: 1
Baseline commit: 0340712
Last kept commit: 0340712dc11bdeeec1c71134d55f2ebf10b482bb
Last kept score: n/a
Results file: C:\HCMUS\OMX\career-dna-vietnam-platform\.omx\worktrees\autoresearch-omx-specs-autoresearch-career-dna-vietnam-20260409t155801z\results.tsv
Candidate artifact: C:\HCMUS\OMX\career-dna-vietnam-platform\.omx\logs\autoresearch\omx-specs-autoresearch-career-dna-vietnam-20260409t155801z\candidate.json
Keep policy: score_improvement

Iteration state snapshot:
```json
{
  "iteration": 1,
  "baseline_commit": "0340712",
  "last_kept_commit": "0340712dc11bdeeec1c71134d55f2ebf10b482bb",
  "last_kept_score": null,
  "previous_iteration_outcome": "error:baseline evaluator error",
  "recent_ledger_summary": [
    {
      "iteration": 0,
      "decision": "error",
      "reason": "baseline evaluator error",
      "kept_commit": "0340712dc11bdeeec1c71134d55f2ebf10b482bb",
      "candidate_commit": null,
      "evaluator_status": "error",
      "evaluator_score": null,
      "description": "initial baseline evaluation"
    }
  ],
  "keep_policy": "score_improvement"
}
```

Operate as a thin autoresearch experiment worker for exactly one experiment cycle.
Do not loop forever inside this session. Make at most one candidate commit, then write the candidate artifact JSON and exit.

Candidate artifact contract:
- Write JSON to the exact candidate artifact path above.
- status: candidate | noop | abort | interrupted
- candidate_commit: string | null
- base_commit: current base commit before your edits
- for status=candidate, candidate_commit must resolve in git and match the worktree HEAD commit when you exit
- base_commit must still match the last kept commit provided above
- description: short one-line summary
- notes: array of short strings
- created_at: ISO timestamp

Supervisor semantics after you exit:
- status=candidate => evaluator runs, then supervisor keeps or discards and may reset the worktree
- status=noop => supervisor logs a noop iteration and relaunches
- status=abort => supervisor stops the run
- status=interrupted => supervisor inspects worktree safety before deciding how to proceed

Evaluator contract:
- command: powershell -NoProfile -File .omx/specs/autoresearch-career-dna-vietnam/eval.ps1
- format: json
- required output field: pass (boolean)
- optional output field: score (number)

Mission content:
```md
# Career DNA Vietnam Autoresearch Mission

## Goal

Research and validate whether Career DNA Vietnam can ship a defensible, evidence-grounded, Vietnam-first MVP for `grade-12 students choosing majors`, while preserving a deterministic assessment and matching core in Spring Boot and a bounded agent runtime for orchestration and explanation.

## Core Questions

1. Which psychometric assessment battery is feasible, auditable, and culturally localizable for MVP?
2. What major-matching formula should exist between deterministic scoring and bounded agent reasoning?
3. How should Vietnam occupation / major taxonomy and crosswalks be modeled, especially against O*NET-style structures?
4. What market evidence strategy is feasible for Vietnam without overclaiming freshness, salary precision, or unsupported demand signals?
5. What should the deferred / later-phase CV parsing strategy be, given that CV ingestion is out of launch MVP?
6. Which Vietnamese NLP stack is actually needed versus optional, across retrieval, classification, entity extraction, and multilingual support?
7. What tool and trust boundaries should separate Spring Boot from the agent runtime?

## Required Deliverable Shape

Write a final report to:

`./.omx/specs/autoresearch-career-dna-vietnam/outputs/final-report.md`

The final report must contain these sections:

- Psychometric Assessment Feasibility
- Career Matching Formula
- Vietnam Occupation Taxonomy / Crosswalk
- Market Evidence Strategy
- CV Parsing Strategy
- Vietnamese NLP Stack
- Spring-Agent Tool Boundaries
- Deterministic vs Agentic Boundary
- Production-ready vs Research-only
- Recommendations
- Open Risks
- Sources

## Locked Boundaries From Prior Product Clarification

- Launch wedge remains `grade-12 students choosing majors`
- Primary decision remains `choose major`
- School linkage is secondary
- Company / employer linkage is later-phase
- Deterministic assessment core remains in Spring Boot
- Agent runtime must not become free-form psychometric truth
- Market evidence should support recommendations at a moderate level, not dominate them
- `IQ / logical reasoning` is optional side signal only
- CV parsing is not part of launch MVP
- B2C comes before B2B

## Research Expectations

- Separate every recommendation into:
  - production-ready now
  - research-only
  - deferred / later-phase
- Make all assumptions explicit
- Prefer official and auditable sources over synthetic or weak public resources
- Challenge the current plan where needed, but do not silently overwrite locked boundaries
- When recommending a formula or architecture change, explain:
  - why
  - what it improves
  - what risk it introduces

## Special Note on CV Parsing

Research CV parsing strategy, but treat it as `deferred / later-phase` by default. Do not reintroduce it into launch MVP unless explicitly justified as a future option with clear tradeoffs.
```

Sandbox policy:
```md
# Career DNA Vietnam Autoresearch Sandbox

## Runtime Mapping

- User-requested keep policy was `keep-everything-important`
- Autoresearch runtime only supports:
  - `score_improvement`
  - `pass_only`
- This mission maps that request to `score_improvement` as the closest runtime-safe behavior

## Working Rules

- Treat [deep-interview-career-dna-vietnam-mvp.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/.omx/specs/deep-interview-career-dna-vietnam-mvp.md) as the current product-boundary source of truth
- Use repo docs under `docs/` as architectural and research context
- Keep deterministic vs agentic boundaries explicit in all findings
- Keep production-ready vs research-only boundaries explicit in all findings
- If a source is weak, synthetic, stale, unlicensed, or misaligned with Vietnam-first use, say so directly
- If a conclusion depends on inference rather than a direct source, label it as inference

## Required Outputs

Primary output:

- `./.omx/specs/autoresearch-career-dna-vietnam/outputs/final-report.md`

Optional supporting outputs:

- `./.omx/specs/autoresearch-career-dna-vietnam/outputs/source-notes.md`
- `./.omx/specs/autoresearch-career-dna-vietnam/outputs/evidence-summary.md`
- `./.omx/specs/autoresearch-career-dna-vietnam/outputs/open-questions.md`

## Evaluator Behavior

- Evaluator reads `outputs/final-report.md`
- Evaluator returns JSON with:
  - `pass`
  - `score`
- Evaluator fails if required sections are missing
- Evaluator fails if research silently promotes:
  - free-form LLM psychometric scoring into MVP truth
  - CV parsing back into launch MVP

## Launch Boundary Reminder

This research run may challenge implementation details, but it must not silently expand launch-MVP scope beyond the prior clarified product boundaries.
```
