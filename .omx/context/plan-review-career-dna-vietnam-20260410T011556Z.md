## Task Statement

Run a deep-interview style review intake for the current Career DNA Vietnam plan and documentation set.

## Desired Outcome

Determine whether the current plan is internally coherent, whether feasibility claims and stack choices conflict, whether the architecture follows good practice, and especially whether the agentic AI design is sound.

## Known Facts / Evidence

- The current docs were recently expanded with:
  - product and business docs
  - subsystem options
  - ADRs
  - updated project/tech/agent docs
- Launch wedge currently locked in prior artifacts:
  - `grade-12 students choosing majors`
  - deterministic assessment and deterministic major-fit core
  - supportive-not-dominant market evidence
  - CV parsing out of launch MVP
  - B2C first
- Existing docs still contain some legacy graduate/switcher assumptions in places.

## Constraints

- This turn is for review and clarification, not implementation.
- Review must pay special attention to conflicts and best-practice issues in the agentic AI design.

## Unknowns / Open Questions

- Should the review optimize for MVP launch sanity or long-term platform soundness when they conflict?
- Which class of issue matters most to the user right now:
  - internal contradictions
  - feasibility realism
  - best-practice deviations
  - agentic design risk

## Likely Codebase Touchpoints

- `docs/project-plan.md`
- `docs/tech-stack.md`
- `docs/agent-architecture.md`
- `docs/subagent-tools-spec.md`
- `docs/architecture/subsystem-options.md`
- `docs/product/mvp-scope.md`
- `docs/decisions/*.md`
