# Test Spec - Consensus Implementation Options

## Acceptance Criteria

1. Assessment-engine recommendation keeps scoring deterministic, versioned, and non-LLM-authored.
2. Role-fit recommendation separates explicit fit truth from later agentic explanation or bounded rerank.
3. Retrieval recommendation preserves source/date filtering and keeps evidence supportive rather than dominant.
4. CV parsing remains out of launch MVP for the grade-12 wedge.
5. Vietnamese NLP recommendation distinguishes clearly between:
   - no dedicated service now
   - targeted later additions
   - full stack rejection for MVP
6. Orchestration runtime recommendation does not assume the current docs' two-runtime split is final.
7. Every rejected option includes a real invalidation rationale.

## Review Checks

1. The plan must reflect the newer launch wedge rather than the older grads/switchers-heavy scope.
2. The plan must show at least one real tradeoff tension for retrieval and orchestration runtime.
3. The plan must distinguish:
   - MVP now
   - postpone
   - research-only / later
