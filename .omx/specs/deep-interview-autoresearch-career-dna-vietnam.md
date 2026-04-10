## Metadata

- Profile: `autoresearch`
- Rounds: `4`
- Final ambiguity: `0.185`
- Threshold: `0.20`
- Context type: `brownfield`
- Interview ID: `6c0c923b-72f0-4a93-a1d0-260e37fb191a`
- Context snapshot: [autoresearch-career-dna-vietnam-20260409T154232Z.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/.omx/context/autoresearch-career-dna-vietnam-20260409T154232Z.md)
- Prior MVP spec: [deep-interview-career-dna-vietnam-mvp.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/.omx/specs/deep-interview-career-dna-vietnam-mvp.md)
- Transcript: [autoresearch-career-dna-vietnam-20260409T154232Z.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/.omx/interviews/autoresearch-career-dna-vietnam-20260409T154232Z.md)

## Mission Draft

Prepare an evidence-grounded research mission for Career DNA Vietnam that validates whether the planned product architecture and methodology are feasible, defensible, and launch-aligned for the grade-12-major-selection MVP.

The mission must investigate seven workstreams:

1. Psychometric assessment feasible for MVP
2. Career / major matching formula
3. Vietnam occupation taxonomy and crosswalk strategy
4. Market evidence strategy for Vietnam
5. CV parsing strategy as deferred / later-phase, not MVP core
6. Vietnamese NLP stack
7. Tool boundaries between Spring Boot and the agent runtime

The research must preserve these already-locked boundaries from the prior MVP spec:

- launch wedge is `grade-12 students choosing majors`
- deterministic assessment and matching core remains in Spring Boot
- agent runtime is bounded and not free-form psychometric truth
- market evidence is supportive, not dominant
- CV parsing is outside launch MVP
- B2C comes before B2B

## Evaluator Draft

Evaluator intent: `balanced`

The evaluator must judge both:

- build/operational feasibility
- research/resource quality and fitness

Concrete evaluator command draft:

```powershell
powershell -NoProfile -Command "$report='.omx\\specs\\autoresearch-career-dna-vietnam\\outputs\\final-report.md'; if (!(Test-Path $report)) { Write-Error 'Missing final report: .omx\\specs\\autoresearch-career-dna-vietnam\\outputs\\final-report.md'; exit 1 }; $text=Get-Content -Raw $report; $required=@('Psychometric Assessment Feasibility','Career Matching Formula','Vietnam Occupation Taxonomy / Crosswalk','Market Evidence Strategy','CV Parsing Strategy','Vietnamese NLP Stack','Spring-Agent Tool Boundaries','Deterministic vs Agentic Boundary','Production-ready vs Research-only','Recommendations','Open Risks','Sources'); $missing=$required | Where-Object { $text -notmatch [regex]::Escape($_) }; if ($missing.Count -gt 0) { Write-Error ('Missing required sections: ' + ($missing -join ', ')); exit 1 }; if ($text -match 'free-form LLM psychometric scoring as MVP truth') { Write-Error 'Invalid conclusion: free-form LLM psychometric scoring promoted to MVP truth'; exit 1 }; if ($text -match 'CV parsing is required in launch MVP') { Write-Error 'Invalid conclusion: CV parsing was promoted back into launch MVP'; exit 1 }; Write-Output 'PASS: Career DNA Vietnam autoresearch report includes required sections and respects locked MVP boundaries.'"
```

## Launch Readiness

- Status: `launch-ready`
- Why:
  - topic is explicit
  - evaluator intent is explicit
  - evaluator command draft is concrete and placeholder-free
  - keep policy is explicit
  - pressure pass completed on the main scope tension
  - launch boundary from the prior MVP spec is preserved

## Seed Inputs

- Topic: `Career DNA Vietnam research mission`
- Slug: `career-dna-vietnam`
- Keep policy: `keep-everything-important`
- Prior requirements artifact: [deep-interview-career-dna-vietnam-mvp.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/.omx/specs/deep-interview-career-dna-vietnam-mvp.md)
- Required research workstreams:
  - psychometric MVP feasibility
  - matching formula
  - Vietnam taxonomy/crosswalk
  - market evidence
  - CV parsing later-phase strategy
  - Vietnamese NLP stack
  - Spring-agent tool boundaries

## Decision Boundaries

- Research may challenge implementation details, but must not silently reopen:
  - launch wedge
  - deterministic-vs-agentic boundary
  - CV parsing being out of MVP
  - B2C-first sequencing
- Research should mark items as:
  - `production-ready`
  - `research-only`
  - `deferred / later-phase`
- CV parsing must remain `deferred / later-phase` in this research mission unless a later planning step explicitly changes product scope

## Blocked Reasons

- None

## Confirmation Bridge

- `refine further`: tighten evaluator rubric or expand scope before launch
- `launch`: use the mission bundle under `.omx/specs/autoresearch-career-dna-vietnam/`
