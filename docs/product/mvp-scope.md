# Career DNA Vietnam MVP Scope

## Launch Wedge

- User: `grade-12 students choosing majors`
- Buyer or trust partner: likely `student + parent`
- Primary delivery: `B2C first`

## Primary Job To Be Done

"Help me understand which occupations fit me best before I finalize university preferences, so I can choose a realistic direction with evidence instead of guessing."

## Primary Output

Every MVP recommendation should answer:

- which occupations fit me best
- why they fit
- what assumptions are driving the result
- what Vietnam market evidence supports the recommendation
- what I should do next

## Secondary Output

- parent-friendly explanation layer
- optional post-v1 occupation-to-major or program bridge

## Out of MVP

- CV parsing
- OCR/Textract
- B2B screening
- deep company linkage
- free-form unconstrained psychometric scoring from chat alone
- major mapping in deterministic v1
- university program recommendation in deterministic v1
- agentic AI in the critical path
- admissions optimization
- tutoring flows

## Scoring Core

The MVP scoring core should include:

- versioned item banks
- response capture against fixed item IDs
- deterministic baseline scoring
- normalized baseline trait/fit outputs
- occupation-first shortlist generation
- explicit partial-data handling and version metadata
- fixed weights of `interest_fit = 0.60`, `work_fit = 0.20`, `market_fit = 0.20`

Core battery:
- RIASEC
- Big Five
- EQ-style SJT
- structured skills/activity inputs

`IQ / logical reasoning`:
- optional side signal only
- not a primary occupation-fit driver

## Deterministic Boundary

- The deterministic baseline remains the launch-MVP critical path.
- The ranked object is the occupation, not the major group.
- The runtime must stay auditable, versioned, and interpretable.
- Any model-assisted explanation or later agentic layer must remain downstream of deterministic occupation ranking.
- The critical path must not require free-form LLM scoring or autonomous reranking.

## Governance Requirement

Minimum MVP governance:
- deterministic occupation ranking kept for every session
- scoring formula version stored with every result
- interest, work-fit, market, and missing-data fields stored separately
- later model-assisted layers must remain clearly labeled and non-authoritative until independently validated

## Evidence Boundary

For launch MVP, market evidence should be `moderate`.

That means:
- broad Vietnam demand/trend/salary context is acceptable
- evidence supports the recommendation
- evidence does not become the dominant recommendation truth
- every market input must carry provenance and snapshot metadata
- stale or missing market evidence must fall back to a neutral contribution instead of hidden inference

## Success Signals

MVP should be judged more by:
- recommendation usefulness
- completion rate
- explanation clarity
- parent/student trust

than by:
- breadth of majors covered
- depth of resume parsing
- sophistication of autonomous conversation

## Scope Implications

Because the launch wedge is narrow:
- keep architecture simple until evidence says otherwise
- keep unrelated later-phase agents out of the main MVP path
- keep retrieval evidence-focused
- keep scoring governance explicit
- keep major mapping explicitly post-v1
- postpone expensive lanes that mainly serve later segments
