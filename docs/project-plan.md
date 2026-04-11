# Career DNA Vietnam Platform Project Plan

> Migration note: this long-form plan predates the occupation-first deterministic v1 pivot. When it conflicts with current MVP wording, treat the following as the source of truth instead: `docs/decisions/adr-occupation-first-deterministic-v1.md`, `docs/architecture/occupation-scoring-contract.md`, and `docs/product/mvp-scope.md`.

## Executive Summary

Career DNA Vietnam is a Vietnam-first AI career guidance platform aimed at reducing career mismatch, unemployment drift, and low-confidence career decisions for students, recent graduates, and early-career professionals. The core opportunity comes from a persistent market mismatch: a large labor pool, weak career-orientation systems, and a lack of localized products that combine psychometric assessment, skills analysis, and current Vietnamese labor-market evidence into actionable next steps.

Planning alignment note:
- this document was originally drafted with stronger emphasis on graduates and switchers
- the current launch wedge is now `grade-12 students choosing majors before university admissions`
- use this document together with [product/mvp-scope.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/product/mvp-scope.md) and [decisions/adr-001-launch-wedge-and-mvp-boundary.md](/C:/HCMUS/OMX/career-dna-vietnam-platform/docs/decisions/adr-001-launch-wedge-and-mvp-boundary.md)
- the scoring strategy has also shifted: MVP may include `POC-production` bounded model scoring, but only with a deterministic baseline, arbitration, and later evaluation-level hardening

The recommended architecture is a two-runtime platform:

- A Java Spring Boot backend as the system of record for users, assessments, recommendations, plans, and operational workflows.
- A Python agent runtime built with the Strands Agents SDK for multi-agent career reasoning, retrieval-augmented market intelligence, and personalized action-plan generation.

This is feasible because the first release can stay narrow:

- Focus on one primary segment first: grade-12 students choosing majors before university admissions.
- Use AWS managed services to reduce infrastructure burden.
- Keep the initial product as one Spring service, one Python agent service/runtime, one ingestion pipeline, and one curated knowledge layer rather than a full microservice estate.

## Problem Statement and Pain Points

The research in [project_painpoints.md](/C:/HCMUS/OMX/project_painpoints.md) points to a strong market gap in Vietnam:

- Students and recent graduates frequently choose fields or jobs that do not fit their strengths, interests, or realistic labor-market demand.
- Existing products in Vietnam provide shallow MBTI-style suggestions but often do not connect assessment results to concrete market demand, salary ranges, skill gaps, and learning roadmaps.
- High-school students and parents lack credible, localized, easy-to-understand tools for career exploration.
- Career switchers need a practical way to compare current skills against adjacent roles and receive step-by-step reskilling guidance.
- The labor market changes faster than static career-advice content can keep up.

The product should solve two hard problems at once:

1. Explain who the user is in an actionable way.
2. Explain what the market wants right now in Vietnam, and what the user should do next.

## Target Users and Primary Jobs To Be Done

The platform should not launch across every segment in phase 1. Start with the most reachable segment and expand deliberately.

| Segment | Why target now | Primary job to be done |
| --- | --- | --- |
| High-school students and parents | Current launch wedge: high-stakes, time-bound decision with strong trust need | "Help us understand which majors and career directions make sense." |
| Final-year students and recent graduates (22-26) | Strong follow-on segment after launch wedge proves usefulness and trust | "Help me understand which career paths fit me and what I should do in the next 3-12 months." |
| Early-career professionals wanting to switch roles or industries (24-32) | Valuable later segment, but it pulls in CV-heavy and adjacency-heavy workflows too early | "Help me decide which next role is realistic and what skills I need to close the gap." |
| SMEs and recruiters | Strong monetization path, but a distinct workflow and sales motion | "Help us screen candidates for role fit and growth potential." |

## Goals, Success Metrics, and Non-Goals

### Goals

- Deliver localized, explainable career recommendations for Vietnam instead of generic personality summaries.
- Combine psychometric signals, skills inventory, and market-demand evidence into one recommendation flow.
- Produce personalized next-step plans: role targets, skill gaps, learning roadmap, and check-ins.
- Build a platform that can later support high-school guidance, parent-facing explainers, and B2B SME screening.

Launch emphasis:
- the launch-MVP outcome is `choose major first`
- school/program linkage is secondary, not the primary optimization target

### Success Metrics

- 70%+ of pilot users complete the end-to-end assessment and receive a recommendation package.
- 60%+ of pilot users rate the recommendation as useful or very useful.
- 50%+ of recommendation responses include at least one cited market-data source or dated evidence block.
- Median time from completed assessment to first actionable recommendation is under 3 minutes.
- p95 latency for non-agent API endpoints is under 700 ms.
- 7-day return rate for users with a saved plan is 25%+ in the pilot.

### Non-Goals

- Building a full ATS or general-purpose job board in phase 1.
- Replacing licensed psychologists or certified human career counselors.
- Making IQ a primary product label or a high-stakes gate for recommendations.
- Supporting every Vietnam labor segment in the first release.

## Scope

### In Scope

- User onboarding and authentication.
- Career profile creation.
- Career DNA assessment using a multi-index approach:
  - Personality: MBTI-style framing for familiarity, but grounded by stronger dimensions where possible.
  - Career preference: Holland/RIASEC.
  - Emotional intelligence or behavioral self-awareness: simplified EQ dimensions.
  - Practical judgment: situational judgment questions.
  - Skills inventory.
- Major recommendation and explanation for grade-12 users.
- Optional school/program linkage by major cluster.
- AI-generated career recommendation report.
- Localized labor-market intelligence with dated evidence.
- Learning path and 3-6-12 month action planning.
- Follow-up check-ins and plan refresh.
- Admin tooling for content and market-data governance.

### Out of Scope

- Full recruiter suite, candidate pipeline management, and employer billing.
- Deep integration with every Vietnamese job platform from day one.
- Resume/CV parsing in the launch wedge.
- Native mobile apps in phase 1.
- Offline-first rural delivery channels in phase 1.
- Voice-first counseling flows in phase 1.

### Follow-on Phase Candidates

- High-school + parent flow with simpler explanations and school/major matching.
- Zalo/Facebook-based advisory channel for lower-friction access.
- B2B SME screening and employer workflows.
- Counselor/copilot workflow for human advisors.
- Scholarship, vocational-center, and microlearning partner integrations.

## Constraints and Assumptions

- Assumption: by "strand sdk" the intended framework is the Strands Agents SDK.
- The platform should stay AWS-native and avoid an overbuilt multi-cloud architecture.
- Core business APIs should remain in Java Spring Boot.
- Agentic workflows may be implemented in Python.
- Vietnam is the primary launch market, so Vietnamese language quality and local labor data freshness matter.
- Psychometric signals must be framed as guidance, not diagnosis.
- Assessment scoring for the MVP should be dual-track:
  - deterministic and versioned baseline scoring remains mandatory
  - bounded model scoring may participate in MVP as `POC-production`
  - free-form unconstrained chat should still not become the only psychometric input
- The launch assessment stack should prioritize open or controllable approaches that can be localized: RIASEC, Big Five, and an internal EQ-style SJT before any licensed MBTI-style premium layer.
- Any data ingestion from third-party job sites must pass legal, contractual, and compliance review before production use.
## Assessment and Career Matching Method

The current documents were strongest on product and infrastructure and less explicit on how assessment becomes occupation matching. The MVP should make that path concrete and auditable.

### Assessment Design Principles

- Use fixed, versioned item banks instead of free-form agent judgment as the base scoring substrate.
- Let the user experience feel conversational if desired, but every prompt should still map to a canonical item or scenario.
- Keep raw responses, scoring rules, normalized scores, and explanation metadata versioned for auditability.
- Treat MBTI-style language as an optional explanation layer, not the core matching engine.
- If model scoring is used in MVP, it should be bounded, typed, and compared against the deterministic baseline rather than replacing the structured assessment flow.

### MVP Assessment Battery

- RIASEC / Holland Code:
  - Primary purpose: occupational interest matching
  - Recommended form: O*NET Interest Profiler 30-item or 60-item form
  - Output: normalized `R`, `I`, `A`, `S`, `E`, `C` scores plus high-point code
- Big Five:
  - Primary purpose: work-style fit and environment preferences
  - Recommended form: IPIP-derived 20-item or 50-item questionnaire
  - Output: normalized `O`, `C`, `E`, `A`, `N` scores and confidence/completeness flags
- EQ-style SJT:
  - Primary purpose: behavioral signals relevant to teamwork, emotion regulation, self-awareness, and conflict handling
  - Recommended form: 12-20 localized situational judgment scenarios with rubric scoring
  - Output: rubric-based scores such as self-awareness, empathy, regulation, and conflict handling
- Skills inventory:
  - Primary purpose: determine current capability and supporting signals around major selection
  - Input: CV parse, self-declared skills, education, projects, certifications, and optional manual corrections

### Scoring Boundary

- Spring Boot should own assessment sessions, item banks, response capture, scoring keys, normalization, and scoring-version metadata.
- The deterministic baseline should produce a `deterministic_assessment_snapshot`.
- A bounded model-scoring lane may produce a separate `model_scoring_snapshot` from structured inputs or bounded derived features.
- Spring should compare both via `scoring_diff` and produce a `scoring_arbitration_verdict`.
- The agent should not score personality traits directly from unconstrained conversation in the MVP.
- If a conversational assessment UX is used, the conversation layer should still submit answers against fixed item IDs and fixed answer options.
- The model-scoring lane should be labeled `POC-production`, not implied to be psychometric-grade.

### Matching Pipeline

1. Compute `interest_fit` from the user RIASEC vector versus major-cluster interest vectors.
2. Compute `work_style_fit` from Big Five, EQ-style outputs, and the scoring arbitration result.
3. Compute `market_fit` from demand, salary, geography, and freshness of evidence through a major-to-role crosswalk.
4. Produce top major candidates first.
5. Let the agent explain tradeoffs, personalize the roadmap, and adapt the recommendation narrative.
6. Expose downstream role families only as supporting evidence, not as the primary launch recommendation object.

### Recommendation Output Contract

Every recommendation package should contain:

- scored assessment snapshot and version metadata
- ranked target major clusters with component fit scores
- deterministic baseline vs model-scoring notes when relevant
- cited market evidence with timestamps
- skill gaps and assumptions
- 3-6-12 month roadmap
- confidence notes and any missing-data warnings

## Architecture Options

| Option | Summary | Strengths | Risks | Delivery complexity | Long-term tradeoffs |
| --- | --- | --- | --- | --- | --- |
| Option A: Spring-first modular monolith with direct Bedrock/model scoring calls | One Spring Boot service owns domain logic and orchestrates recommendation generation directly | Lowest engineering footprint, one primary runtime, fast start | Agent/model orchestration can tangle with domain code; slower iteration for scoring and synthesis experiments | Medium | Better MVP simplicity, but may constrain faster iteration later |
| Option B: Spring domain platform + thin Python Strands runtime for bounded model scoring and recommendation synthesis | Spring Boot owns source-of-truth APIs; Python handles bounded model scoring, evidence synthesis, and roadmap generation | Better separation for the moving AI parts without making the whole system swarm-heavy | More moving parts than Option A; requires explicit API and event contracts | Medium | Better if model scoring and synthesis become the real iteration surface |
| Option C: Serverless-first Lambda + Step Functions + thin Java admin layer | Most business logic decomposed into serverless units, heavy use of orchestrators | Good elasticity, minimal server management | Higher design complexity, more fragmented debugging, Java + streaming agent UX is less natural | High | Good for burst workloads, but not the simplest path for a rich interactive career platform |

See also: [Agentic Pattern Adoption Review](./agentic-pattern-adoption.md)

## Recommended Architecture

### Recommendation

Default to a conditional architecture rule:

- use `Option A` as the MVP baseline if bounded model scoring and recommendation synthesis stay modest enough to live cleanly inside the Spring-first delivery lane
- upgrade to `Option B` only if `bounded model scoring + recommendation synthesis` become the real moving AI parts of MVP

Keep the first system shape intentionally small:

- 1 Spring Boot service for core APIs, baseline scoring, arbitration, and admin operations
- 0 or 1 Python agent service/runtime for bounded model scoring and recommendation synthesis, depending on the rule above
- 1 ingestion pipeline for job-market and knowledge content
- 1 primary relational database
- 1 RAG knowledge layer for market and guidance evidence

### System Context

The product serves authenticated end users through a web application. The web app calls the Spring backend for onboarding, profiles, assessments, and retrieval of completed recommendations. Complex recommendation jobs are delegated to the agent runtime asynchronously only when the chosen MVP architecture keeps a separate runtime. The agent runtime, when present, pulls user context through controlled tools/APIs, queries curated market intelligence, generates recommendations, then saves outputs back to the domain backend.

### Major Components

- Web frontend for onboarding, assessment, reports, and progress tracking
- Amazon Cognito for authentication
- Java Spring Boot backend on ECS Fargate
- Aurora PostgreSQL for transactional data
- Amazon S3 for resumes, reports, market-data artifacts, and exported recommendations
- Python Strands agent runtime on Amazon Bedrock AgentCore Runtime or ECS Fargate fallback
- Amazon Bedrock for model access and guardrails
- AgentCore Gateway or equivalent internal tool surface for safe agent access to domain APIs
- SQS/EventBridge for asynchronous recommendation jobs
- Curated market-intelligence knowledge base backed by S3 and vector search
- CloudWatch and AgentCore Observability for telemetry

### CV Ingestion Notes

- CV ingestion should be cost-aware and quality-aware.
- The backend should first determine whether a resume is text-based or scan-based.
- Text-based PDFs should use direct extraction first.
- Textract should be used when OCR or layout understanding is needed.
- Parsed output should be normalized into structured resume fields and a reusable `resume_summary` artifact before the agent consumes it.
- Extraction results should be cached and tied to file hash or artifact version so the same resume is not reprocessed unnecessarily.
### Data Flow

1. User signs in and completes onboarding.
2. User completes assessment.
3. Spring backend persists profile, raw responses, deterministic baseline scoring, and any bounded model-scoring artifacts.
4. Spring backend emits an asynchronous recommendation job when the chosen runtime split requires it.
5. The orchestration layer loads user context via approved tools and invokes only the bounded nodes needed for scoring synthesis, market evidence, roadmap, and QA.
6. The system combines baseline scoring, model scoring, arbitration output, and curated market evidence.
7. A synthesis step produces the recommendation package and action plan.
8. A response QA/safety layer verifies output quality and policy compliance.
9. Final recommendation is written back through the Spring backend and exposed to the user in the app.
10. Follow-up check-in jobs are scheduled for later plan refresh.

### External Integrations

- Model access via Amazon Bedrock
- Knowledge-base content from curated market and education sources
- Optional future integrations with Vietnamese job platforms, course catalogs, and messaging channels

### Agent Architecture

Use a deterministic graph-like orchestration for the main advisory workflow, not an unconstrained swarm. The user-facing experience must be reproducible and auditable.

Recommended specialist agents:

| Agent | Responsibility | Input | Output |
| --- | --- | --- | --- |
| Supervisor / Router | Decide which specialist path to run and compose the final workflow | User request, profile state, task type | Execution plan |
| Assessment Interpreter | Transform baseline scoring, model scoring, and arbitration outputs into explainable strengths, work preferences, and risk flags | Deterministic and model scoring snapshots plus scoring diff | Normalized user capability profile |
| Major Fit Engine | Compare user profile against major clusters and the major-to-role bridge | User capability profile, major taxonomy, crosswalk | Ranked target major clusters |
| Market Intelligence Agent | Retrieve and summarize Vietnamese labor-market evidence | Major clusters, linked occupational families, region, date range | Demand, salary, skill, and trend evidence |
| Learning Path Planner | Convert major candidates and evidence into 3-6-12 month plans | Ranked major clusters and evidence bundle | Learning roadmap |
| Response QA / Safety Agent | Check for unsupported claims, harmful framing, sensitive issues, and missing evidence | Draft recommendation package | Approved or flagged recommendation |

Agent design recommendation:

- Run the main path as a Strands Graph-style workflow.
- Use specialist agents as tools or graph nodes, not free-roaming chat peers.
- Reserve open-ended multi-agent exploration for internal research or admin workflows, not the core consumer response path.

### Scalability Approach

- Keep synchronous APIs small and transactional.
- Push heavy AI work onto asynchronous queues.
- Scale Spring and agent runtimes independently.
- Store raw content in S3 and keep transactional records in Aurora.
- Add caching only after measuring latency hotspots.

### Observability Approach

- Use Spring Boot Actuator, Micrometer, and CloudWatch for backend operational metrics.
- Use AgentCore Observability and CloudWatch for agent traces, tool-call latency, and failure reasons.
- Log every recommendation with model metadata, source timestamps, and evaluation status.
- Keep audit records for generated recommendations and later user feedback.

### Security Posture

- Cognito for authentication and token issuance.
- Least-privilege IAM roles per runtime.
- Secrets Manager + KMS for sensitive configuration and encryption.
- Bedrock Guardrails or equivalent output-policy controls for high-risk advisory content.
- Private networking between Spring and agent runtimes where possible.
- Explicit user consent for storing assessments, resumes, and recommendation history.

### Why This Option Can Win Later

Option B is the preferred upgrade path, not the unconditional MVP default:

- Spring Boot remains the durable business backbone either way.
- Python + Strands becomes attractive when bounded model scoring and recommendation synthesis are the moving AI parts that need faster iteration.
- AWS managed services can still reduce operational burden if and when the extra runtime is justified.
- The split can let the AI layer evolve faster while keeping the domain layer stable, but only if the product actually needs that extra degree of independence.
- The architecture should start small and earn the extra runtime through real MVP pressure, not just preference.

## Functional Requirements

| ID | Requirement | Why it exists | Related pain point |
| --- | --- | --- | --- |
| FR-1 | The system must let users create accounts, manage profiles, and consent to data usage. | User identity and consent are foundational for personalized advice and sensitive data handling. | Personalized guidance requires profile context |
| FR-2 | The system must support a multi-index assessment flow, not MBTI alone. | MBTI-only outputs are too shallow for actionable career guidance. | Existing tools are shallow and generic |
| FR-3 | The system may later ingest and parse resumes/CVs for non-launch segments. | Career switchers and graduates need advice grounded in existing experience. | Hard to know real next steps |
| FR-3a | When CV ingestion is enabled, the system must prefer low-cost direct text extraction for text-based resumes and use OCR only when needed. | Resume ingestion cost should stay proportional to actual document complexity. | Cost control and operational efficiency |
| FR-3b | When CV ingestion is enabled, the system must cache extraction results for previously seen resume files. | Duplicate uploads or retries should not repeatedly incur parsing cost. | Cost control and ingestion resilience |
| FR-4 | The system must generate ranked major recommendations with explanations. | Users need interpretable, not black-box, outcomes. | Career confusion and mismatch |
| FR-5 | The system must cite dated market evidence in recommendations where relevant. | Advice must connect to current demand and local market context. | Static or generic guidance is weak |
| FR-6 | The system must generate 3-6-12 month action plans. | Users need operational next steps, not just a personality label. | Existing results do not drive action |
| FR-7 | The system must store recommendation history and allow revisits. | Career decisions evolve; recommendations should be revisited over time. | Career planning is iterative |
| FR-8 | The system must support follow-up check-ins and plan refresh. | The product should drive progress, not one-time novelty usage. | Users need continued direction |
| FR-9 | The system must allow admins to manage curated market and guidance content. | Purely ungoverned AI responses are risky and hard to trust. | Need local relevance and quality control |
| FR-10 | The system must log model usage, source usage, and output status for audits. | Trust, safety, debugging, and quality evaluation require traceability. | Advice quality must be explainable |
| FR-11 | The system must support Vietnamese-language output with localized terminology. | Local trust and adoption depend on language quality. | Vietnam-specific market and users |
| FR-12 | The system must support a later B2B screening extension without rewriting the core profile model. | The likely monetization path expands beyond B2C. | SME hiring inefficiency |
| FR-13 | The system must score assessment responses deterministically from versioned item banks. | Psychometric scoring must be auditable and stable across runs. | Trust, reproducibility, and assessment integrity |
| FR-13a | The system may run bounded model scoring as a separate lane, but it must store deterministic baseline, model scoring output, and arbitration metadata together. | MVP can support agentic scoring experimentation without losing auditability. | Hybrid POC-production scoring |
| FR-14 | The system must generate major-fit rankings from explicit component scores rather than agent intuition alone. | Users and operators need explainable matching logic before narrative generation. | Major-selection quality and explainability |
| FR-15 | The system must store assessment version, translation version, and scoring version with each assessment snapshot. | Results must remain interpretable after questionnaires or wording evolve. | Auditability and longitudinal comparison |

## Non-Functional Requirements

| Category | Target | Notes |
| --- | --- | --- |
| Availability | 99.5% monthly for MVP | Raise after product-market fit and stronger ops maturity |
| Performance | p95 under 700 ms for non-agent APIs; recommendation-job acknowledgement under 2 seconds | Recommendation generation itself can be asynchronous |
| Agent response time | First streamed or visible progress update under 6 seconds; full recommendation package under 45 seconds for standard jobs | Use queues and staged UX for long tasks |
| Security | All PII encrypted at rest and in transit; least-privilege IAM; secret rotation for service credentials | User assessments and resumes are sensitive |
| Privacy/compliance | Clear consent, retention rules, export/delete workflow, and auditability | Sensitive psychometric and career data |
| Maintainability | One primary domain service and one agent runtime in MVP | Avoid early microservice sprawl |
| Operability | Structured logs, traces, metrics, DLQs for async jobs, dashboarded SLA/SLOs | Needed for AI and queue debugging |
| Cost guardrails | Budget alarms, per-request AI cost tracking, capped retrieval depth, model routing by task complexity | AI costs can drift quickly |

## User Stories

| Persona | Story | Outcome | Acceptance notes |
| --- | --- | --- | --- |
| Grade-12 student | As a student preparing university preferences, I want to know which major groups fit me and why, so that I can make a more confident decision. | Receives ranked major clusters with explanation and next actions | Output must cite strengths, assumptions, and market evidence |
| Repeat user | As a returning user, I want to revisit and refresh my plan, so that my guidance stays relevant. | Gets updated plan and progress view | Recommendations should be versioned |
| Admin/editor | As a platform operator, I want to curate trusted market content, so that generated advice stays grounded. | Can manage sources and content status | Changes must be auditable |
| Parent or guardian | As a parent, I want simple explanations of a student's result, so that I can support the decision. | Gets simplified explanation | Candidate for phase 2 |
| SME hiring manager | As an SME recruiter, I want structured fit insights, so that I can screen better. | Gets role-fit support | Candidate for phase 3 |

## Data Strategy

### Core Entities

- User
- Consent record
- Assessment session
- Assessment item bank
- Assessment item response
- Assessment dimension score
- Assessment snapshot
- Resume/CV artifact
- Major taxonomy entry
- Major-to-role crosswalk entry
- Career recommendation package
- Action-plan milestone
- Market-intelligence source
- Evidence snippet / citation
- Follow-up check-in

### Data Ownership and System of Record

- Spring Boot + Aurora PostgreSQL is the system of record for user, assessment, plan, and audit entities.
- S3 stores raw uploaded documents, exported reports, and ingestion artifacts.
- RAG/vector infrastructure stores derived retrieval material, not the canonical user profile.
- The agent runtime should not own durable user truth; it should read via tools and write back via the Spring backend.
- Agents should consume scored assessment snapshots by default; raw response-level access should be restricted to specific debugging or evaluation workflows.

### External Datasets and Model Policy

The project now has a wider set of candidate public datasets and pre-trained models. They should not all be treated the same way.

- Production source of truth should remain:
  - official assessment frameworks and versioned internal item banks
  - curated major taxonomy and major-to-role crosswalk metadata
  - curated market evidence with source governance
  - internal scored assessment snapshots
- Public datasets and models should be used selectively for one of three purposes:
  - taxonomy or FAQ bootstrapping
  - offline evaluation and prototype baselines
  - optional Vietnamese NLP support such as retrieval, NER, or sentiment
- Public text-to-personality datasets and models should not silently replace the deterministic baseline in the MVP.
- A bounded model-scoring lane may still be allowed as `POC-production`, but only with explicit arbitration, versioning, and later evaluation hardening.
- Synthetic or tiny career-recommendation datasets should not define production career-fit logic.
- A detailed resource-by-resource evaluation is captured in [ai-resource-evaluation.md](./ai-resource-evaluation.md).
- The operational per-agent mapping is captured in [subagent-tools-spec.md](./subagent-tools-spec.md).

Current recommendation:

- Use official O*NET and IPIP-based assets for assessment and occupation structure.
- Use public Big Five response datasets mainly for scoring validation and test coverage.
- Use public job-title and career-QA datasets to bootstrap taxonomy and FAQ layers after review.
- Use Vietnamese transformer backbones only where they clearly improve Vietnamese NLP tasks.
### Retention, Analytics, and Migration Notes

- Store raw assessment answers only when needed and justified; otherwise store derived scores plus explainability metadata.
- Keep dated snapshots of labor-market evidence so recommendations can cite recency.
- Separate user-generated artifacts from curated market knowledge.
- Instrument recommendation outcomes and user feedback for offline evaluation.
- Design data contracts so future B2B and school flows reuse the same profile and recommendation primitives.

## Security, Compliance, and Operational Concerns

- Treat psychometric and career-planning data as sensitive personal data.
- Avoid deterministic claims such as "you are unfit for role X"; prefer probabilistic guidance and tradeoff language.
- Avoid using "IQ" as a marketing surface in the first release; use "logical reasoning" or "problem-solving profile" where possible.
- Require human review for policy-sensitive content updates and high-risk recommendation templates.
- Put DLQs and replay workflows around async recommendation jobs.
- Keep strong source governance for any labor-market ingestion pipeline.
- If model scoring participates in MVP production, document:
  - deterministic-vs-model disagreement thresholds
  - fallback rules
  - confidence semantics
  - evaluation path from POC-level to evaluation-level

## Delivery Phases and Milestones

| Phase | Outcome | Dependencies | Exit criteria |
| --- | --- | --- | --- |
| Phase 0: Foundations | Architecture baseline, data model, IaC, auth, CI/CD, observability | AWS account, repo setup, domain model decisions | Environments deploy successfully; auth and health checks work |
| Phase 1: Guided MVP | Onboarding, assessment flow, profile store, recommendation jobs, curated market evidence, recommendation report | Core content taxonomy, first curated evidence corpus, UX copy | Pilot users can complete flow and receive actionable plans |
| Phase 1.5: Recommendation Quality | Better prompts, evaluation suite, source citations, follow-up refresh jobs | Pilot feedback, evaluation rubric | Recommendation usefulness and citation coverage reach agreed target |
| Phase 2: Growth Channels | Parent/student flow, course integrations, messaging channels, stronger localization | Product-market fit signals | New segments onboard without core rewrite |
| Phase 3: Monetization | SME screening, employer workflows, B2B reporting | Stable profile model, permissions model | First paid B2B workflows are production ready |

## Feasibility Assessment

| Area | Assessment |
| --- | --- |
| Team fit | Feasible for a small team if the MVP stays to one Spring service, one agent runtime, and one curated ingestion pipeline |
| Timeline realism | Reasonable if phase 1 stays focused on grade-12 major selection and keeps later-phase complexity out of the core |
| Dependency maturity | Strong: Spring Boot, ECS Fargate, Aurora, Cognito, S3, SQS/EventBridge, Bedrock, and Strands all have clear production paths |
| Build vs buy leverage | High leverage from AWS managed services and Strands; custom work stays focused on domain logic, assessment design, and content quality |
| Main unknowns | Vietnamese-language advisory quality, model-scored psychometric trust at POC level, legal boundaries for market-data ingestion, and retention/engagement after first report |

### Why it is feasible

- The value proposition is strong and locally differentiated if the product moves beyond MBTI-only advice.
- The technical stack can be implemented without inventing new infrastructure patterns.
- The platform can launch with curated market knowledge before attempting broad automated crawling.
- The agent layer can remain narrow and high-value rather than trying to automate everything.

## Risk Matrix

| Risk | Likelihood | Impact | Mitigation | Owner/area |
| --- | --- | --- | --- | --- |
| MBTI-style advice is perceived as shallow or pseudoscientific | Medium | High | Use a multi-index model and frame results as guidance, not deterministic truth | Product + AI |
| AI recommendations hallucinate unsupported labor-market claims | Medium | High | Require retrieval-backed evidence blocks and QA/safety review before final response | AI platform |
| Data ingestion from job sources creates legal or contractual issues | Medium | High | Start with curated/licensed or clearly permitted sources; legal review before automated production ingestion | Data + legal |
| Vietnamese-language quality is inconsistent across user segments | Medium | High | Build evaluation sets in Vietnamese and review outputs with local experts | AI quality |
| In-house EQ-style SJT is poorly calibrated or culturally awkward | Medium | High | Pilot on a representative Vietnamese cohort, review with domain experts, and version scenarios conservatively | Product + assessment design |
| Architecture becomes too complex too early | Medium | Medium | Keep MVP to one Spring service, one agent runtime, one ingestion worker | Engineering |
| AI infrastructure cost spikes under usage growth | Medium | Medium | Route cheaper tasks to lighter models, use async flows, cap context size, add per-request cost telemetry | Platform |
| Users over-trust recommendations in sensitive life decisions | Medium | High | Add product disclaimers, explanation framing, and escalation-to-human pathways | Product + compliance |
| Recommendation freshness degrades as market shifts | High | Medium | Date-stamp evidence, schedule refreshes, and monitor stale-source ratios | Data platform |

## Open Questions

- What level of disagreement between deterministic baseline and model scoring is acceptable in MVP?
- Will market intelligence be curated manually at first, partner-sourced, or partially automated?
- Is a web-only launch acceptable, or is a messaging-first channel required for go-to-market?
- What level of human review is required before a recommendation is shown to a user?
- How will Vietnamese translations and localized scenario wording be validated before psychometric scores are treated as decision inputs?
- Is B2B SME monetization a year-1 priority or a later expansion?
- Which privately owned or higher-quality datasets are eligible for the POC-production model-scoring lane?

## Verification Plan

- Validate the domain model with 10-20 representative user interviews before locking the MVP workflow.
- Run offline evaluation sets for Vietnamese recommendation quality, evidence grounding, and safety.
- Verify every generated recommendation stores source timestamps and model metadata.
- Load-test the Spring API and async queue path separately.
- Pilot with a narrow user cohort and measure completion rate, perceived usefulness, and plan revisit behavior.
- Review the final output with at least one human career advisor or domain expert before scaling.
