## Task Statement

Run a coordinated team documentation overhaul for Career DNA Vietnam and upgrade the repo docs into a more complete planning/specification set.

## Desired Outcome

Produce a coherent, fuller documentation set that covers:
- business insight and market framing
- product scope and launch wedge
- architecture and implementation options
- major subsystem tradeoffs
- clearer MVP vs later-phase boundaries
- diagrams / visualization support
- explicit rationale for chosen vs postponed directions

## Known Facts / Evidence

- Current docs are planning-heavy but still reflect an older `graduates / switchers` emphasis in places.
- Prior deep-interview spec changed the launch wedge to `grade-12 students choosing majors`.
- Current repo already has:
  - `docs/project-plan.md`
  - `docs/tech-stack.md`
  - `docs/agent-architecture.md`
  - `docs/subagent-tools-spec.md`
  - `docs/ai-resource-evaluation.md`
  - `docs/agentic-pattern-adoption.md`
  - `docs/research-links.md`
  - rendered diagrams plus diagram source files under `diagrams/`
- Prior ralplan-style pass produced subsystem tradeoff guidance and implementation verdict artifacts under `.omx/plans/`.

## Constraints

- This subtree is docs/diagrams only; do not invent implementation status.
- Preserve source-of-truth boundaries from the MVP spec:
  - grade-12 major-selection launch wedge
  - deterministic assessment/matching core
  - supportive-not-dominant market evidence
  - CV parsing out of launch MVP
  - B2C first
- Production-ready vs research-only must stay explicit.
- Tradeoffs should be documented, not hidden.

## Unknowns / Open Questions

- Which docs should be rewritten vs kept with edits
- Whether to introduce a docs IA with folders/index pages
- Whether diagrams need regeneration after structural updates

## Likely Codebase Touchpoints

- `docs/project-plan.md`
- `docs/tech-stack.md`
- `docs/agent-architecture.md`
- `docs/subagent-tools-spec.md`
- `docs/ai-resource-evaluation.md`
- `docs/agentic-pattern-adoption.md`
- `docs/research-links.md`
- `diagrams/architecture_diagram.py`
- `diagrams/agent_flow_diagram.py`
