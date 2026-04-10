# Career DNA Vietnam Platform Agent Architecture

See also: [Agentic Pattern Adoption Review](./agentic-pattern-adoption.md)

Planning note:
- this document still carries some assumptions from the older graduates/switchers-centric architecture
- for the current launch wedge, `grade-12 students choosing majors`, CV-heavy and B2B-heavy paths should be read as later-phase by default
- this document now treats `bounded model scoring` as a first-class MVP lane, but only at `POC-production` maturity

## Why this design changed

Your proposed specialist agents are the right direction. The main gap was not more specialists. The main gaps were control and psychometric boundary definition:

- one orchestrator to decide which agents run
- one safety/QA gate before any result is shown
- one clear separation between B2C guidance, B2B matching, 24/7 chat, and scheduled follow-up

That means the final design should keep your domain-specialist agents, but add two control agents:

- `Supervisor Agent`
- `Policy and QA Agent`

## Final recommended agent set

Launch-MVP core:
- `Supervisor Agent`
- `Psychometric Agent`
- `Model Scoring Agent`
- `Cognitive Agent`
- `Market Agent`
- `Roadmap Agent`
- `Policy and QA Agent`

Later-phase by default:
- `Skill Inventory Agent`
- `Chat Agent`
- `Check-in Agent`
- `Matching Agent`

| Agent | Main role | Why it should stay separate |
| --- | --- | --- |
| Supervisor Agent | Route tasks, decide flow, aggregate outputs, avoid calling every agent on every request | Needed to prevent chaos and unnecessary latency/cost |
| Psychometric Agent | Guide the assessment UX and collect structured responses | Useful for a conversational user experience, but should not become the only scoring truth source |
| Model Scoring Agent | Score bounded psychometric features from structured inputs and emit a typed model scoring snapshot | Lets MVP support POC-level model scoring without turning the system into free-form chat inference |
| Skill Inventory Agent | Parse CV, extract skills, infer experience, detect gaps | Needs document parsing and structured JSON output |
| Cognitive Agent | Run situational judgment and reasoning-style evaluation without framing it as IQ | Sensitive flow with stricter phrasing and guardrails |
| Market Agent | Query the curated market evidence layer for demand, salary, regional trends, and required skills | Freshness, citations, and retrieval boundaries should be isolated here |
| Roadmap Agent | Produce structured 3/6/12 month plans | Long-form structured output with milestone formatting |
| Matching Agent | Score candidate-vs-JD fit for B2B | Different business rules and only relevant in employer flow |
| Chat Agent | Vietnamese 24/7 assistant over saved profile, plans, and approved knowledge sources | Conversational memory and ongoing assistance are distinct from the main assessment flow |
| Check-in Agent | Trigger follow-up after 3 months and refresh guidance | Async and scheduled, not request-response |
| Policy and QA Agent | Validate safety, evidence quality, framing, and unsupported claims before release | Mandatory gate for sensitive career guidance |

## Deterministic Assessment Engine

This should exist outside the agent graph.

For the MVP, psychometric scoring should not be performed by a free-form agent. The recommended boundary is dual-track:

- the frontend or a conversational wrapper presents fixed items or scenarios
- the Spring assessment engine stores responses against canonical item IDs
- the Spring assessment engine computes the deterministic baseline and versions the result
- the Model Scoring Agent consumes bounded structured inputs and emits a separate `model_scoring_snapshot`
- Spring stores both snapshots, computes `scoring_diff`, and applies arbitration before the final recommendation path continues

That means:
- the Psychometric Agent is primarily an experience/input layer
- the deterministic baseline remains the audit reference
- the Model Scoring Agent may participate in MVP production only as `POC-production`

Recommended MVP battery:

- RIASEC using O*NET Interest Profiler 30 or 60 items
- Big Five using an IPIP-derived 20-item or 50-item form
- EQ-style using a localized SJT with rubric scoring
- `IQ / logical reasoning` only as an optional side signal, not a primary recommendation driver

## Recommended additions beyond your list

### 1. Supervisor Agent

This is not optional.

Without a supervisor:

- the chat agent starts duplicating specialist logic
- the roadmap agent may run before skill gaps are stable
- the market agent may be called too often
- B2B matching logic can leak into B2C flows

Responsibilities:

- classify the request
- choose the minimal path
- merge outputs from specialists
- decide whether to call the QA gate
- persist final results through approved tools

### 2. Policy and QA Agent

This is also not optional because your product is sensitive.

It should explicitly block:

- deterministic statements about a user's future
- unsupported salary claims
- low-confidence market statements without date/source
- harmful or stigmatizing language
- overconfident interpretation of psychometric or reasoning signals

## How the agents should communicate

### Core rule

Specialists should not freely call each other in an open swarm.

Use this pattern:

1. Supervisor receives the request.
2. Supervisor calls only the agents needed for that request.
3. Specialists return structured outputs.
4. Supervisor assembles a draft package.
5. Policy and QA Agent approves or rejects.
6. Approved result is returned to the user or saved for later use.

### Diagram reading guide

The connector labels in the diagrams are event names or service-handoff notes. They are intentionally explicit so the flow is auditable and the arrow meaning is obvious.

Examples:

- `request recommendation` means the user asks the Supervisor Agent to start a guided flow.
- `publish recommendation job` means the Spring backend hands work to the async queue.
- `3-month follow-up trigger` means EventBridge wakes the Check-in Agent.
- `approve release` means the Policy and QA Agent has cleared the draft package for delivery.

### Mermaid version

Launch-MVP core flow:

```mermaid
flowchart TB
   classDef actor fill:#ffffff,stroke:#2d3748,stroke-width:1px,color:#111827;
   classDef hub fill:#e8f4ff,stroke:#94a3b8,stroke-width:1px,color:#111827;
   classDef specialist fill:#eef6ff,stroke:#94a3b8,stroke-width:1px,color:#111827;
   classDef store fill:#f8fafc,stroke:#cbd5e1,stroke-width:1px,color:#111827;
   classDef qa fill:#fff7ed,stroke:#f59e0b,stroke-width:1px,color:#111827;
   classDef delivery fill:#ecfdf5,stroke:#10b981,stroke-width:1px,color:#111827;

   user["B2C user\ngrade-12 student"]:::actor
   subgraph entry["Entry Points"]
      supervisor["Supervisor Agent\nroute + aggregate"]:::hub
   end

   subgraph profile["Profile Build Specialists"]
      psycho["Psychometric Agent\nassessment UX + interpretation"]:::specialist
      modelscore["Model Scoring Agent\nbounded scoring lane"]:::specialist
      cognitive["Cognitive Agent\nSJT + reasoning eval"]:::specialist
      profile_store[("Profile + assessment store")]:::store
   end

   subgraph rec["Recommendation Specialists"]
      market["Market Agent\nmarket evidence + salary"]:::specialist
      roadmap["Roadmap Agent\n3 / 6 / 12 month plan"]:::specialist
      qa["Policy and QA Agent\nsafety + evidence gate"]:::qa
      search[("Knowledge base / evidence index")]:::store
   end

   subgraph delivery["Delivery"]
      final["Final recommendation /\nmajor report"]:::delivery
   end

   user -->|request recommendation| supervisor

   supervisor -->|trigger psychometric event| psycho
   supervisor -->|trigger bounded model scoring| modelscore
   supervisor -->|trigger reasoning evaluation| cognitive
   psycho -->|submit responses for scoring| profile_store
   modelscore -->|persist model scoring snapshot| profile_store
   cognitive -->|persist reasoning signals| profile_store

   supervisor -->|request market evidence| market
   supervisor -->|draft learning roadmap| roadmap
   market -->|query evidence index| search
   roadmap -->|safety and evidence review| qa
   market -->|citation and freshness check| qa

   supervisor -->|assemble final package| final
   qa -->|approve release| final
   final -->|deliver user response| user
```

Later-phase extensions:
- Chat Agent
- Check-in Agent
- Skill Inventory Agent
- Matching Agent

## Main flows

### Flow A: First-time B2C career guidance

1. User starts an assessment or recommendation request.
2. Supervisor starts the profile-building path.
3. The assessment experience collects responses against fixed item banks; a Psychometric Agent can guide the UX if needed.
4. The deterministic assessment engine scores the session and saves an `assessment_snapshot`.
5. The Model Scoring Agent scores bounded features from structured inputs and saves a `model_scoring_snapshot`.
6. Spring computes `scoring_diff` and a `scoring_arbitration_verdict`.
7. Structured skill/activity or ambition signals are merged into the user profile if the launch UX collects them.
8. Cognitive Agent runs SJT / reasoning evaluation if enabled.
9. Supervisor merges the baseline snapshot, model scoring snapshot, arbitration verdict, and structured user signals into one profile.
10. Market Agent retrieves demand, salary, and role-skill evidence through the major-to-role bridge.
11. Roadmap Agent creates the 3/6/12 month plan.
12. Policy and QA Agent validates the package.
13. Final recommendation is saved and shown to the user.

### Flow B: 24/7 Vietnamese chatbot

Later-phase by default, not required for the smallest feasible MVP.

1. User asks a conversational question.
2. Chat Agent loads memory from DynamoDB.
3. Chat Agent decides whether it can answer directly from memory/RAG.
4. If deeper reasoning is needed, Chat Agent asks Supervisor for specialist outputs.
5. Supervisor runs only the necessary specialists, usually Market or Roadmap.
6. Policy and QA Agent checks the final answer if it includes advice or claims.
7. Chat Agent returns the answer and stores conversation state.

### Flow C: 3-month follow-up

Later-phase by default, not required for launch MVP.

1. EventBridge triggers the Check-in Agent.
2. Check-in Agent fetches the user's prior plan and latest status.
3. Supervisor re-runs only the needed specialists:
   - Market Agent for freshness
   - Roadmap Agent for revised milestones
   - optionally Skill Inventory Agent if a new CV exists
4. Policy and QA Agent checks the refreshed package.
5. User receives a follow-up summary.

### Flow D: B2B employer matching

Later-phase by default, not required for launch MVP.

1. Recruiter uploads JD or selects a target role.
2. Matching Agent compares the JD to candidate profile outputs.
3. Matching Agent may pull:
   - Skill Inventory output
   - Psychometric summary
   - Market Agent evidence for role benchmark context
4. Policy and QA Agent checks culture-fit wording to avoid overclaiming.
5. B2B fit report is returned only in employer workflow.

## Communication rules

### Allowed direct calls

- Chat Agent -> Supervisor
- Check-in Agent -> Supervisor
- Supervisor -> any specialist
- Supervisor -> Policy and QA Agent
- Matching Agent -> Market Agent only when benchmark context is required

### Disallowed direct calls

- Psychometric Agent -> Market Agent
- Cognitive Agent -> Roadmap Agent
- Skill Inventory Agent -> Chat Agent
- Chat Agent -> Matching Agent in B2C mode

Reason:

These direct specialist-to-specialist hops create hidden logic and make evaluation harder.

## Shared state and storage

| Component | Purpose |
| --- | --- |
| Aurora PostgreSQL | Source of truth for users, assessments, recommendations, and B2B reports |
| S3 | CVs, uploaded artifacts, exported reports |
| Bedrock Knowledge Bases + Aurora PostgreSQL vector store | Curated market evidence retrieval and citation-backed role context |
| DynamoDB | Optional chat memory, session memory, and lightweight check-in state |
| EventBridge | Scheduled check-ins and async orchestration triggers |

## Resume Extraction Boundary

Resume ingestion should stay separate from career reasoning.

Current wedge note:
- for the grade-12 launch wedge, this section is later-phase reference material
- do not interpret it as launch-MVP scope

Recommended boundary:

- Spring receives the uploaded CV and stores the raw artifact.
- A resume-extraction path determines whether the file is text-based or scan-based.
- Text-based documents should use direct extraction first.
- Amazon Textract should be used as a fallback for scanned or low-quality documents or when layout understanding is necessary.
- Extraction output should be normalized into structured fields and a `resume_summary` artifact.
- The Skill Inventory Agent should consume the normalized resume artifact, not the raw file, by default.
- Extraction results should be cached by file hash or artifact version to avoid repeated OCR cost.
## Tool contracts

The agents should not write directly to storage except through controlled tool surfaces.

The detailed runtime mapping lives in [subagent-tools-spec.md](./subagent-tools-spec.md).

Recommended tools:

- `get_user_profile`
- `get_assessment_definition`
- `get_assessment_history`
- `submit_assessment_response`
- `score_assessment_session`
- `get_assessment_snapshot`
- `score_model_assessment`
- `get_model_scoring_snapshot`
- `get_scoring_arbitration_verdict`
- `get_cv_artifact`
- `parse_cv_to_skill_json`
- `query_market_demand`
- `query_salary_benchmark`
- `save_recommendation_package`
- `save_chat_memory`
- `schedule_followup`
- `load_followup_context`
- `load_job_description`
- `save_b2b_matching_report`

## What I would keep exactly as you proposed

- Psychometric Agent
- Skill Inventory Agent
- Cognitive Agent
- Market Agent
- Roadmap Agent
- Matching Agent
- Chat Agent
- Check-in Agent

## What I would add

- Supervisor Agent
- Policy and QA Agent

## What I would not add yet

- A separate "resume coach" agent
- A separate "report writer" agent
- A separate "citation agent"
- A broad free-roaming psychometric swarm

Reason:

Those can stay as internal capabilities inside Roadmap, Market, or Supervisor until the system proves they are bottlenecks. For the current launch wedge, `Skill Inventory`, `Chat`, `Check-in`, and `Matching` should not be treated as mandatory main-path agents.

## Deployment recommendation

- Run the agent runtime in Python with Strands.
- Keep the orchestration graph explicit.
- Expose Spring domain actions as approved tools, not raw database access.
- Use DynamoDB memory only for conversational context, not as the source of truth for assessments or reports.
- Keep Bedrock Knowledge Bases and vector retrieval behind the Market Agent and cache hot evidence paths where appropriate.
- Treat model scoring as a bounded service lane, not as unconstrained chat reasoning.

## Diagram reference

Use the dedicated Mermaid flow here:

- Mermaid flow in this document
- [agent_flow_diagram.py](/C:/HCMUS/OMX/career-dna-vietnam-platform/diagrams/agent_flow_diagram.py) for the legacy image-based version
- [career-dna-agent-flow.png](/C:/HCMUS/OMX/career-dna-vietnam-platform/diagrams/career-dna-agent-flow.png) for the legacy rendered image
