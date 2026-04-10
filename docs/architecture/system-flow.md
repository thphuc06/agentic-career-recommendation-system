# System Flow And Visualization Notes

## Recommended MVP Flow

```mermaid
flowchart TD
    A[Student starts assessment] --> B[Spring Boot assessment session]
    B --> C[Deterministic scoring]
    C --> D[Major-fit shortlist]
    D --> E[Evidence retrieval]
    E --> F[Agentic explanation and roadmap]
    F --> G[Recommendation package]
    G --> H[Student and parent-facing view]
```

## Deterministic vs Agentic Split

### Deterministic

- item bank selection
- answer capture
- scoring
- normalized outputs
- shortlist generation

### Agentic

- explanation
- evidence synthesis
- roadmap drafting
- confidence notes

## Visualization Guidance

Use diagrams to show three separate views:

1. product flow
2. system ownership boundary
3. phase roadmap from MVP to later expansion

Current diagram source files:
- [architecture_diagram.py](/C:/HCMUS/OMX/career-dna-vietnam-platform/diagrams/architecture_diagram.py)
- [agent_flow_diagram.py](/C:/HCMUS/OMX/career-dna-vietnam-platform/diagrams/agent_flow_diagram.py)

Recommended next diagram updates:
- add a launch-wedge-focused flow for grade-12 users
- mark `CV parsing`, `B2B`, and `company linkage` as later-phase
- visually separate `deterministic core` from `agentic layer`
