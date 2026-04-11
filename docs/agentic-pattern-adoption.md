# Career DNA Vietnam Platform Agentic Pattern Adoption Review

> Superseded-for-v1 note: this review remains useful for later-phase agent design, but the deterministic MVP critical path is now occupation-first and non-agentic. Use `docs/decisions/adr-occupation-first-deterministic-v1.md` and `docs/architecture/occupation-scoring-contract.md` for v1 execution rules.

Log date: April 8, 2026

Sources reviewed:
- Agentic Patterns catalog: https://www.agentic-patterns.com/patterns
- Inversion of Control: https://agentic-patterns.com/patterns/inversion-of-control/
- Dual-Use Tool Design: https://agentic-patterns.com/patterns/dual-use-tool-design/
- Tool Use Steering via Prompting: https://agentic-patterns.com/patterns/tool-use-steering-via-prompting/
- Agent SDK for Programmatic Control: https://agentic-patterns.com/patterns/agent-sdk-for-programmatic-control/
- Code Mode MCP Tool Interface Improvement Pattern: https://agentic-patterns.com/patterns/code-first-tool-interface-pattern/
- LLM-Friendly API Design: https://agentic-patterns.com/patterns/llm-friendly-api-design/
- Agent-First Tooling and Logging: https://agentic-patterns.com/patterns/agent-first-tooling-and-logging/
- Discrete Phase Separation: https://agentic-patterns.com/patterns/discrete-phase-separation/
- Plan-Then-Execute Pattern: https://agentic-patterns.com/patterns/plan-then-execute-pattern/
- Initializer-Maintainer Dual Agent Architecture: https://agentic-patterns.com/patterns/initializer-maintainer-dual-agent/
- Feature List as Immutable Contract: https://agentic-patterns.com/patterns/feature-list-as-immutable-contract/
- Continuous Autonomous Task Loop Pattern: https://agentic-patterns.com/patterns/continuous-autonomous-task-loop-pattern/
- Distributed Execution with Cloud Workers: https://agentic-patterns.com/patterns/distributed-execution-cloud-workers/
- Structured Output Specification: https://agentic-patterns.com/patterns/structured-output-specification/
- Schema Validation Retry with Cross-Step Learning: https://agentic-patterns.com/patterns/schema-validation-retry-cross-step-learning/
- Workflow Evals with Mocked Tools: https://agentic-patterns.com/patterns/workflow-evals-with-mocked-tools/
- CriticGPT-Style Code Review: https://agentic-patterns.com/patterns/criticgpt-style-evaluation/
- Human-in-the-Loop Approval Framework: https://agentic-patterns.com/patterns/human-in-loop-approval-framework/
- Context-Minimization Pattern: https://agentic-patterns.com/patterns/context-minimization-pattern/
- Dynamic Context Injection: https://agentic-patterns.com/patterns/dynamic-context-injection/
- Layered Configuration Context: https://agentic-patterns.com/patterns/layered-configuration-context/
- Filesystem-Based Agent State: https://agentic-patterns.com/patterns/filesystem-based-agent-state/
- Progressive Complexity Escalation: https://agentic-patterns.com/patterns/progressive-complexity-escalation/
- Background Agent with CI Feedback: https://agentic-patterns.com/patterns/background-agent-ci/
- Coding Agent CI Feedback Loop: https://agentic-patterns.com/patterns/coding-agent-ci-feedback-loop/
- Code-Over-API Pattern: https://agentic-patterns.com/patterns/code-over-api-pattern/
- Spectrum of Control / Blended Initiative: https://agentic-patterns.com/patterns/spectrum-of-control-blended-initiative/

## Executive Verdict

Yes, the library is highly relevant to the Career DNA architecture, but not in the naive sense of "apply all patterns".

The current architecture should adopt a selective subset of patterns that strengthen:

- deterministic boundaries around assessment and matching
- tool and data contracts between Spring Boot and Python agents
- evidence-grounded retrieval and output validation
- safe autonomy for background workflows and high-risk actions
- developer workflow for building and testing the agent system itself

Most of the value comes from around 15-20 patterns. Many of the remaining patterns are interesting but are either:

- overkill for the current scale
- aimed at coding-agent infrastructure rather than product runtime
- too research-heavy for the MVP
- useful later, after the core product proves itself

## Adoption Levels

### Adopt now

These patterns fit the current architecture immediately and should influence implementation details.

- Inversion of Control
- Discrete Phase Separation
- Structured Output Specification
- Schema Validation Retry with Cross-Step Learning
- Workflow Evals with Mocked Tools
- LLM-Friendly API Design
- Dual-Use Tool Design
- Agent SDK for Programmatic Control
- Agent-First Tooling and Logging
- Tool Use Steering via Prompting
- Human-in-the-Loop Approval Framework
- Context-Minimization Pattern
- Layered Configuration Context
- Filesystem-Based Agent State
- Progressive Complexity Escalation
- Spectrum of Control / Blended Initiative

### Adopt later or selectively

These are useful, but they should not block the MVP.

- Code-Over-API Pattern
- Code Mode MCP Tool Interface Improvement Pattern
- Background Agent with CI Feedback
- Coding Agent CI Feedback Loop
- CriticGPT-Style Code Review
- Dynamic Context Injection
- Initializer-Maintainer Dual Agent Architecture
- Feature List as Immutable Contract
- Distributed Execution with Cloud Workers

### Not recommended for the current product architecture

These are either too heavy, too generic, or mismatched with the current phase.

- Continuous Autonomous Task Loop Pattern
- most RL or self-improvement patterns such as Agent RFT or MemRL
- debate-heavy or search-heavy reasoning patterns as a default runtime path
- enterprise-zero-trust or custody patterns that do not match your current scope

## Category-by-Category Review

### 1. Orchestration & Control

This is the most relevant category for your architecture.

#### Inversion of Control

Why it fits:

- Your current design already assumes the user or backend gives a high-level request, while the `Supervisor Agent` decides which specialist path to run.
- This matches the pattern's core idea: the human should define guardrails and goals, but the agent should decide the middle steps.

Where it applies:

- `Supervisor Agent`
- `Check-in Agent`
- background recommendation job execution

Expected result:

- less brittle orchestration than hardcoding every specialist order
- cleaner division between business rules and agent reasoning

Why not overdo it:

- your system still needs deterministic boundaries around assessment scoring and role-fit generation, so inversion of control should stop at orchestration, not invade scoring truth

#### Discrete Phase Separation

Why it fits:

- Your architecture already separates assessment, matching, market retrieval, roadmap generation, and QA.
- The pattern explicitly warns against mixing research, planning, and execution in one context window.

Where it applies:

- recommendation job pipeline
- content ingestion workflows
- any future admin research or taxonomy-building workflow

Expected result:

- lower context contamination
- easier debugging of where a recommendation went wrong
- clearer artifacts between phases

Concrete adoption:

- keep `deterministic_assessment_snapshot`, `model_scoring_snapshot`, `major_fit_candidate_list`, and `market_evidence_snapshot` as phase handoff artifacts

#### Plan-Then-Execute Pattern

Why it fits:

- This is valuable for high-risk subflows where tool choices should be frozen before untrusted content comes back.
- It is especially relevant for admin actions, content updates, and any future B2B operation with side effects.

Where it applies:

- policy-sensitive admin tools
- content publishing flows
- future employer-side automation

Expected result:

- lower prompt-injection risk in tool-rich flows
- easier audit of which tools were allowed to run

Why not use it everywhere:

- the consumer recommendation flow benefits from more flexible orchestration, so use this pattern selectively for constrained or risky lanes

#### Progressive Complexity Escalation

Why it fits:

- Your product is exactly the kind of system that could fail by trying too much too early.
- The pattern argues to launch low-complexity, high-reliability capabilities first.

Where it applies:

- product scope planning
- agent rollout planning
- deciding which subagents are active in phase 1

Expected result:

- safer MVP
- fewer embarrassing hallucinations in psychometrics or labor-market advice

What it means for your architecture:

- launch with deterministic baseline assessment, major-fit, evidence-backed explanations, and basic roadmap generation
- if model scoring is included, keep it bounded and explicitly labeled `POC-production`
- delay open-ended psychometric scoring, heavy chat autonomy, and employer automation until later

#### Initializer-Maintainer Dual Agent Architecture

Why it fits:

- This is not a runtime product pattern. It is a build-and-maintain pattern for your development workflow.
- Your project already has many docs and long-lived decisions. This pattern is useful for the engineering process around the product.

Where it applies:

- internal dev workflow
- documentation maintenance
- long-running implementation tracks

Expected result:

- less drift across sessions
- cleaner continuity for future agent-led implementation work

Decision:

- adopt for development workflow, not for end-user runtime

#### Feature List as Immutable Contract

Why it fits:

- Also mainly a build workflow pattern.
- Useful when you start implementing the actual product backlog, especially around assessment, scoring, and recommendation acceptance criteria.

Where it applies:

- engineering backlog
- test spec artifacts
- acceptance criteria management

Expected result:

- prevents vague “done” claims
- forces stronger verification discipline

Decision:

- use for implementation planning, not as a runtime system feature

#### Continuous Autonomous Task Loop Pattern

Why it does not fit now:

- This is mainly for autonomous coding loops, not for your end-user runtime.
- For the product itself, fully continuous autonomous loops would raise trust and safety risks.

Decision:

- do not adopt for product runtime
- maybe useful for internal build automation later, but still risky and unnecessary now

#### Distributed Execution with Cloud Workers

Why it only fits later:

- This is relevant if you eventually run many parallel coding or agent execution jobs with worktree-style isolation.
- Your current architecture does not need this complexity yet.

Where it may apply later:

- large-scale internal eval runs
- enterprise-scale batch recommendation refreshes
- multi-tenant heavy workloads

Decision:

- defer until scale proves the need

### 2. Tool Use & Environment

This category is directly relevant to your Spring + AgentCore Gateway + Strands setup.

#### Dual-Use Tool Design

Why it fits:

- One of the strongest fits in the whole library.
- Your internal domain tools should work for both humans and agents.

Where it applies:

- Spring Boot domain APIs
- admin tooling
- CLI or internal dev utilities
- subagent tool contracts

Expected result:

- lower maintenance cost
- easier manual debugging
- consistent behavior between admin UI and agent execution

Concrete implication:

- if a human admin can manually fetch a role-fit snapshot or re-run evidence retrieval, the agent should use the same interface family

#### LLM-Friendly API Design

Why it fits:

- Another must-adopt pattern.
- Your tool contracts are only as reliable as the APIs behind them.

Where it applies:

- all AgentCore Gateway-exposed endpoints
- `get_assessment_snapshot`
- `get_resume_summary`
- `get_major_fit_candidates`
- `search_market_evidence`

Expected result:

- fewer tool-call mistakes
- easier schema validation and retries
- better self-correction by agents

Concrete implication:

- flat, explicit, versioned endpoints
- clear parameter names
- actionable error messages
- avoid deeply nested payloads unless truly needed

#### Agent SDK for Programmatic Control

Why it fits:

- Your runtime is not just chat. It includes background jobs, follow-up refreshes, and maybe admin or evaluation scripts.
- This pattern aligns with your use of Strands and managed runtime surfaces.

Where it applies:

- background recommendation jobs
- check-in automation
- evaluation harnesses
- internal admin scripts

Expected result:

- cleaner non-interactive automation
- easier batch workflows and cron-like jobs

#### Agent-First Tooling and Logging

Why it fits:

- Your agents need machine-readable outputs from internal tools and logs.
- This matters especially for CI, background jobs, and tool-rich orchestration.

Where it applies:

- Spring service error responses
- worker logs
- resume extraction pipeline logs
- evaluation and QA tooling

Expected result:

- less context waste on noisy logs
- easier parsing of diagnostics
- better observability and retries

#### Tool Use Steering via Prompting

Why it fits:

- Even with good tool design, agents still need prompt-level steering.
- Your docs already contain tool-selection guidance informally; this pattern just makes it explicit.

Where it applies:

- Supervisor system prompts
- Market Agent prompts
- Skill Inventory Agent prompts
- admin/research prompts

Expected result:

- fewer wrong tool choices
- more predictable agent behavior

#### Code-Over-API Pattern

Why it partially fits:

- It is useful for data-heavy offline or background processing, especially when lots of data should not flow through the model context.
- But it is not a universal runtime default for your product.

Where it fits:

- batch data normalization
- role-taxonomy crosswalk building
- large evidence preprocessing
- offline evaluation jobs

Where it does not fit well:

- consumer-facing recommendation pipeline where typed service outputs are already small and explicit

Decision:

- adopt selectively in offline pipelines, not as the main runtime interaction model

#### Code Mode MCP Tool Interface Improvement Pattern

Why it partially fits:

- Interesting if your MCP-like tool layer becomes too chatty or token-heavy.
- Right now, your runtime can stay simpler by using narrow tool contracts and deterministic services.

Where it might fit later:

- large fan-out admin workflows
- batch operations over many roles or users
- heavy evidence synthesis jobs

Decision:

- not needed for MVP
- revisit if intermediate tool JSON becomes a token bottleneck

### 3. Reliability & Eval

This category is also a very strong fit.

#### Structured Output Specification

Why it fits:

- This should be mandatory in your architecture.
- Your agents already depend on artifact handoffs, so free-form outputs are a bad fit.

Where it applies:

- all inter-agent handoffs
- recommendation draft structure
- QA verdicts
- market evidence snapshots
- resume summaries

Expected result:

- reliable downstream integration
- easier persistence
- better auditability

#### Schema Validation Retry with Cross-Step Learning

Why it fits:

- Even with schemas, generation will fail sometimes.
- This pattern gives you a practical retry loop without pretending the first attempt always works.

Where it applies:

- any agent generating structured outputs
- especially `Market Agent`, `Roadmap Agent`, and `Policy and QA Agent`

Expected result:

- fewer brittle failures
- cleaner recovery from malformed outputs

#### Workflow Evals with Mocked Tools

Why it fits:

- This is one of the best patterns for your project.
- You have many tools with side effects or external dependencies, but you still need end-to-end behavior tests.

Where it applies:

- recommendation pipeline evals
- market-evidence retrieval tests
- follow-up workflow tests
- admin-tool tests

Expected result:

- higher confidence in prompt + tool integration
- earlier detection of workflow regressions

#### LLM Observability

Why it fits:

- Your architecture is multi-step and evidence-sensitive.
- Without trace-level observability, debugging will be painful.

Where it applies:

- agent runtime tracing
- tool-call telemetry
- recommendation generation spans
- QA and failure analysis

Expected result:

- faster debugging
- better incident analysis
- better cost visibility

#### CriticGPT-Style Code Review

Why it partially fits:

- For your product runtime, the more relevant version is not “code review,” but “specialized critique step.”
- You already have `Policy and QA Agent`, which is basically the product analogue of this pattern.

Where it applies:

- recommendation package review
- policy-sensitive language review
- internal engineering workflow for generated code or prompts

Expected result:

- more robust QA than simple self-checking

Decision:

- adopt conceptually in `Policy and QA Agent`
- do not overfit to the literal coding-agent use case

### 4. Security & Safety

This category matters a lot because your domain is sensitive.

#### Human-in-the-Loop Approval Framework

Why it fits:

- Perfect fit for high-risk actions.
- Your system may later publish advice, change content sources, or execute admin operations with compliance impact.

Where it applies:

- admin content publishing
- source governance changes
- destructive maintenance operations
- future B2B employer-facing actions with real side effects

Expected result:

- safe autonomy without blocking the whole system

#### Context-Minimization Pattern

Why it fits:

- Your chatbot and agent flows will ingest untrusted user text and external evidence.
- You should not keep tainted text hanging around longer than necessary.

Where it applies:

- chat flows
- free-text assessment answers if you later collect them
- RAG retrieval with user queries
- support workflows

Expected result:

- lower prompt-injection risk
- lower context bloat

#### Action-Selector Pattern

Why it fits partially:

- Not for the whole recommendation system.
- Very useful for a narrow subset of high-risk admin or routing actions where you want an allowlist.

Where it applies:

- admin action routers
- notification routing
- constrained support actions

Expected result:

- almost trivial auditability for certain high-risk subflows

#### PII Tokenization and Sandboxed Tool Authorization

Why they fit:

- Your system handles psychometric and career data, which is sensitive.
- These patterns align with your security posture even if they are not yet written deeply into the current docs.

Where they apply:

- user profile storage and logs
- tool authorization at AgentCore Gateway
- evaluation logs and replay artifacts

Expected result:

- lower exposure of user-sensitive data
- cleaner least-privilege enforcement

### 5. Context & Memory

Relevant, but should be applied narrowly.

#### Layered Configuration Context

Why it fits:

- Strong fit for the engineering and agent configuration side.
- Your project already has multiple docs and architectural constraints that should load as layered guidance.

Where it applies:

- agent operating instructions
- environment-specific behavior
- project-specific agent context

Expected result:

- less prompt duplication
- more consistent agent behavior

#### Filesystem-Based Agent State

Why it fits:

- Very useful for long-running background workflows and offline evaluation.
- Your current design already uses persisted artifacts and stateful outputs.

Where it applies:

- background recommendation jobs
- check-in flows
- offline eval runs
- recovery from failures in ingestion pipelines

Expected result:

- resumability
- less lost work after interruption or crash

#### Dynamic Context Injection

Why it fits partially:

- Useful for internal developer workflows and admin research flows.
- Less central to the consumer-facing runtime.

Where it applies:

- internal debugging
- content operations
- development and data review workflows

Expected result:

- faster targeted investigation without bloating the whole context

### 6. UX & Collaboration

Important for product behavior and safe operations.

#### Spectrum of Control / Blended Initiative

Why it fits:

- Your product should not force one interaction mode on everyone.
- Some users need deterministic reports; some need follow-up chat; admins need strong review controls.

Where it applies:

- end-user experience modes
- admin review flows
- future counselor/copilot mode

Expected result:

- clearer boundaries between self-serve automation and guided assistance

#### Agent-Friendly Workflow Design

Why it fits:

- Mostly for internal team workflow rather than user runtime.
- Relevant because your team will be building and maintaining a multi-agent product.

Where it applies:

- internal dev tooling
- content operations
- eval workflows

Expected result:

- lower friction for ongoing maintenance

### 7. Feedback Loops

Useful mostly for product iteration and engineering workflow.

#### Background Agent with CI Feedback

Why it fits partially:

- Strong fit for your internal engineering workflow.
- Not a core runtime pattern for the product itself.

Where it applies:

- implementation of backend and agent code
- doc updates and validation workflow

Expected result:

- faster iteration on the codebase itself

#### Coding Agent CI Feedback Loop

Same verdict:

- useful for your development process
- not directly for the end-user runtime

#### Incident-to-Eval Synthesis and Iterative Prompt & Skill Refinement

Why they fit later:

- As soon as you have real user failures or QA misses, you should convert them into new evals.

Where they apply:

- recommendation failures
- citation misses
- unsafe wording regressions

Expected result:

- the system improves from real incidents instead of relying on intuition

### 8. Learning & Adaptation

Mostly not for now.

#### Why not now

Patterns like Agent RFT, MemRL, or other learning-heavy loops are interesting, but they do not belong in your MVP architecture.

Reason:

- you still need to prove your deterministic assessment, role-fit, retrieval, and roadmap loops first
- self-improving or RL-heavy systems would add risk and complexity too early

Decision:

- keep this category in the long-term research bucket only

## Best Pattern-to-Component Mapping

| Component | Patterns that fit best | Why |
| --- | --- | --- |
| Supervisor Agent | Inversion of Control, Discrete Phase Separation, Structured Output Specification, Schema Validation Retry | Gives flexible orchestration with strict handoffs |
| Assessment engine | Structured Output Specification, Progressive Complexity Escalation | Keeps deterministic baseline scoring stable while allowing bounded model-scoring comparison |
| Major-fit engine | LLM-Friendly API Design, Structured Output Specification, Action-Selector for constrained admin paths | Makes major-first ranking easier to expose and audit |
| Resume extraction pipeline | Dual-Use Tool Design, Agent SDK for Programmatic Control, Code-Over-API selectively, Filesystem-Based Agent State | Supports a clean extraction workflow with resumability |
| Market Agent / RAG | Workflow Evals with Mocked Tools, LLM Observability, Context-Minimization, Structured Output Specification | Needed for cited, debuggable, low-risk evidence retrieval |
| Policy and QA Agent | CriticGPT-style critique, Human-in-the-Loop Approval Framework, Schema Validation Retry | Makes QA a real gate instead of a soft suggestion |
| Chat Agent | Spectrum of Control, Context-Minimization, Structured Output Specification for internal artifacts | Keeps chat helpful without letting it corrupt core truth |
| Check-in Agent | Inversion of Control, Filesystem-Based Agent State, Progressive Complexity Escalation | Refreshes prior plans safely and incrementally |
| B2B extension | Human-in-the-Loop Approval Framework, Plan-Then-Execute, stronger schema and eval patterns | Employer-facing automation is higher-risk and needs tighter control |
| Engineering workflow | Initializer-Maintainer, Feature List as Immutable Contract, Background Agent with CI Feedback, Coding Agent CI Feedback Loop | Improves how the team builds and verifies the product |

## Recommended Adoption Order

### Adopt immediately

1. Structured Output Specification
2. Discrete Phase Separation
3. Inversion of Control
4. Dual-Use Tool Design
5. LLM-Friendly API Design
6. Workflow Evals with Mocked Tools
7. Schema Validation Retry with Cross-Step Learning
8. Human-in-the-Loop Approval Framework
9. Context-Minimization Pattern
10. Progressive Complexity Escalation

### Adopt in the next wave

1. Agent SDK for Programmatic Control
2. Agent-First Tooling and Logging
3. Filesystem-Based Agent State
4. Spectrum of Control / Blended Initiative
5. CriticGPT-style critique inside QA
6. Title- or content-oriented dynamic context injection for internal workflows

### Defer until scale or maturity demands it

1. Code Mode MCP Tool Interface Improvement Pattern
2. Distributed Execution with Cloud Workers
3. Continuous Autonomous Task Loop Pattern
4. RL and self-improving memory patterns
5. debate and search-heavy orchestration patterns as a default runtime path

## Final Verdict

Your current architecture direction is already aligned with the library in several ways, especially if you keep the new dual-track scoring lane bounded and explicitly evaluated:

- you are separating baseline truth, model scoring, and agent interpretation into explicit layers
- you are using specialist roles rather than a single giant assistant
- you already have a QA and evidence gate in the design

What the library adds is not a new architecture. It adds discipline.

The most valuable changes are:

- stricter structured outputs everywhere
- stronger eval and retry loops
- safer approval gates for high-risk actions
- better tool and API design for agent consumption
- more explicit phase separation and rollout discipline

The main thing you should not do is chase every fancy pattern. Your product needs reliability more than cleverness.
