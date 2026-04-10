# Career DNA Vietnam MVP Scope

## Launch Wedge

- User: `grade-12 students choosing majors`
- Buyer or trust partner: likely `student + parent`
- Primary delivery: `B2C first`

## Primary Job To Be Done

"Help me choose which major group fits me best before I finalize university preferences."

## Primary Output

Every MVP recommendation should answer:

- which major groups fit me best
- why they fit
- what assumptions are driving the result
- what Vietnam market evidence supports the recommendation
- what I should do next

## Secondary Output

- optional school/program linkage by major cluster
- parent-friendly explanation layer

## Out of MVP

- CV parsing
- OCR/Textract
- B2B screening
- deep company linkage
- free-form unconstrained psychometric scoring from chat alone
- admissions optimization
- tutoring flows

## Scoring Core

The MVP scoring core should include:

- versioned item banks
- response capture against fixed item IDs
- deterministic baseline scoring
- normalized baseline trait/fit outputs
- bounded model scoring from structured inputs
- deterministic-vs-model comparison
- major-first shortlist generation

Core battery:
- RIASEC
- Big Five
- EQ-style SJT
- structured skills/activity inputs

`IQ / logical reasoning`:
- optional side signal only
- not a major-fit primary driver

## Dual-Track Boundary

### Deterministic baseline

- remains the audit reference
- remains required even if model scoring is enabled
- should be stable, versioned, and interpretable

### Bounded model scoring

- may participate in MVP as `POC-production`
- must consume structured assessment inputs, not arbitrary free chat
- must emit typed artifacts with:
  - model version
  - confidence
  - rationale anchors
  - disagreement markers against the deterministic baseline

### Agentic layer may:
- score within the bounded scoring lane
- explain the shortlist
- synthesize evidence
- draft the roadmap
- adapt the narrative

### Agentic layer may not:
- silently replace the deterministic baseline without arbitration
- overclaim unsupported market predictions
- treat unvalidated public checkpoints as mature psychometric truth

## Governance Requirement

The MVP may accept `POC-production` model scoring, but it must not pretend that this is production-best-practice psychometric validation.

Minimum MVP governance:
- deterministic baseline kept for every session
- model scoring snapshot stored separately
- scoring diff logged
- fallback rule when disagreement is high
- later move to evaluation-level evidence before promoting the model path further

## Evidence Boundary

For launch MVP, market evidence should be `moderate`.

That means:
- broad Vietnam demand/trend/salary context is acceptable
- evidence supports the recommendation
- evidence does not become the dominant recommendation truth

## Success Signals

MVP should be judged more by:
- recommendation usefulness
- completion rate
- explanation clarity
- parent/student trust

than by:
- breadth of occupations covered
- depth of resume parsing
- sophistication of autonomous conversation

## Scope Implications

Because the launch wedge is narrow:
- keep architecture simple until evidence says otherwise
- keep unrelated later-phase agents out of the main MVP path
- keep retrieval evidence-focused
- keep scoring governance explicit
- postpone expensive lanes that mainly serve later segments
