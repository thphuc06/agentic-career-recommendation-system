# Career DNA Vietnam Platform Tech Stack

## Decision Summary

Recommended stack:

- Core backend: Java 21 + Spring Boot 3.5.x
- Assessment and scoring engine: deterministic scoring service inside Spring Boot
- AI/agent runtime: Python 3.12+ + Strands Agents SDK
- Cloud: AWS-native
- Primary hosting: Amazon ECS on AWS Fargate for Spring Boot; Amazon Bedrock AgentCore Runtime for the Python agent runtime, with ECS Fargate as an operational fallback if AgentCore adoption is deferred
- Model access: Amazon Bedrock
- Primary relational store: Amazon Aurora PostgreSQL
- Knowledge / evidence layer: Amazon S3 + Amazon Bedrock Knowledge Bases backed by Aurora PostgreSQL vector storage
- Optional conversational memory: Amazon DynamoDB for chat/session memory only, not for canonical profile truth
- Auth: Amazon Cognito
- Async coordination: Amazon SQS + Amazon EventBridge
- Security and secrets: AWS Secrets Manager + AWS KMS
- Observability: Spring Actuator/Micrometer + Amazon CloudWatch + AgentCore Observability
- IaC: AWS CDK

This stack keeps the business system stable in Java while letting the AI workflow evolve quickly in Python.

See also: [Agentic Pattern Adoption Review](./agentic-pattern-adoption.md)

## Recommended Architecture Pattern

- Spring Boot owns user, assessment, recommendation, audit, and admin truth.
- Python Strands owns complex orchestration, specialist-agent collaboration, and advisory synthesis.
- The agent runtime should access the domain layer through a constrained tool surface, not direct database ownership.
- Recommendation generation should be asynchronous by default.
- The main user-facing agent workflow should use deterministic graph orchestration, not free-form swarms.

## Assessment and Matching Boundary

- Psychometric and career-interest scoring for the MVP should be deterministic and versioned, not inferred ad hoc by an agent.
- The assessment engine should use fixed item banks:
  - Holland / RIASEC: O*NET Interest Profiler 30-item or 60-item form
  - Big Five: IPIP-derived 20-item or 50-item form
  - EQ-style: an internal situational judgment test with rubric scoring across self-awareness, empathy, emotional regulation, and conflict handling
- The Spring domain backend should own:
  - item-bank definitions
  - scoring keys and reverse-key rules
  - normalized score calculation
  - assessment versioning and audit metadata
- The agent layer should consume a scored `assessment_snapshot`, not raw free-form chat, as the primary psychometric input.
- Initial occupation matching should be mostly deterministic:
  - `interest_fit` from RIASEC profile vs occupation profile
  - `work_style_fit` from Big Five and EQ-style proxies vs occupation work styles
  - `skill_fit` from CV and skill inventory vs role requirements
  - `market_fit` from demand, salary, and location evidence
- The agent should explain and personalize the recommendations after those fit signals are computed, not replace the scoring engine.

## Capability-to-Component Map

| Capability | Choice | Why chosen |
| --- | --- | --- |
| User authentication | Amazon Cognito | Native AWS identity, OAuth/OIDC support, lower auth burden |
| Web application hosting | AWS Amplify Hosting with Next.js | Fast web delivery, easy CI/CD, suitable for B2C launch |
| Domain backend | Spring Boot on ECS Fargate | Matches your Java requirement and supports mature domain/API patterns |
| Assessment scoring | Deterministic Spring service + versioned item bank tables | Keeps psychometric scoring auditable, explainable, and independent of model drift |
| AI orchestration | Strands Agents SDK in Python | Better fit for specialist-agent orchestration than embedding everything in Spring |
| LLM access | Amazon Bedrock | AWS-native model access and governance |
| Tool access for agents | AgentCore Gateway or internal MCP-compatible wrapper | Safe, controlled access from agent runtime to domain actions |
| Transactional storage | Aurora PostgreSQL | Strong fit for relational user/profile/recommendation data |
| Knowledge artifacts | Amazon S3 | Cheap, durable storage for resumes, reports, and source artifacts |
| RAG layer | Bedrock Knowledge Bases with Aurora PostgreSQL vector store | Keeps retrieval grounded and AWS-native |
| Session memory | DynamoDB only if conversational memory is needed | Useful for chat continuity without polluting canonical recommendation data |
| Async job handling | SQS + EventBridge | Reliable decoupling for recommendation jobs and refresh workflows |
| Telemetry | CloudWatch + AgentCore Observability | Operational + agent-specific visibility |
| Secrets and encryption | Secrets Manager + KMS | Standard AWS security baseline |

## Dependency Inventory

| Layer | Choice | Why chosen | Official docs | Install/runtime notes | Risks |
| --- | --- | --- | --- | --- | --- |
| Frontend | Next.js + AWS Amplify Hosting | Fast web delivery and good fit for a web-first launch | https://nextjs.org/docs, https://docs.aws.amazon.com/amplify/latest/userguide/welcome.html | Prefer SSR or static-hybrid setup for SEO and content pages | Adds a Node.js lane if your team is mostly Java/Python |
| Backend runtime | Java 21 + Spring Boot 3.5.x | Mature ecosystem, strong domain modeling, production tooling | https://docs.spring.io/spring-boot/docs/current/reference/, https://docs.spring.io/spring-boot/docs/3.2.12/reference/html/documentation.html | Use Actuator, Validation, Security, Data JPA, Flyway | Spring 4 exists, but 3.5.x is the safer ecosystem choice today |
| Container platform | Amazon ECS with AWS Fargate | Managed container operations without cluster management | https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html | Use separate services for Spring and any Fargate-based workers | Cost can drift if services idle at large reserved sizes |
| Identity | Amazon Cognito | Managed auth and token issuance | https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-console.html | Use user pools for app auth; integrate roles carefully for admin flows | Hosted UX and customization can feel limiting |
| Agent SDK | Strands Agents SDK | Clean multi-agent and provider abstraction for Python agent workflows | https://strandsagents.com/0.2.x/, https://strandsagents.com/latest/documentation/docs/api-reference/python/multiagent/graph/, https://strandsagents.com/1.0.x/documentation/docs/user-guide/deploy/operating-agents-in-production/ | Pin the SDK version and keep agent prompts/config explicit | The framework evolves quickly; version drift must be managed |
| Agent runtime | Amazon Bedrock AgentCore Runtime | AWS-native managed runtime for agent workloads | https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-getting-started.html | Good primary choice for agent deployment; keep ECS fallback path available | Newer managed service; team may prefer ECS familiarity at first |
| Agent tools | Amazon Bedrock AgentCore Gateway | Turns APIs and Lambda functions into agent-compatible tools via MCP | https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/gateway-using.html | Expose only approved tool surface, not raw internal endpoints | Overexposing tools increases policy and security risk |
| LLM and policies | Amazon Bedrock + Guardrails | Centralized model access and safety controls | https://docs.aws.amazon.com/bedrock/latest/userguide/what-is-bedrock.html, https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html | Route cheap tasks to smaller models and deeper reasoning to stronger models | Provider and model availability vary by region |
| Transactional data | Amazon Aurora PostgreSQL | Strong relational store with PostgreSQL compatibility | https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/AuroraPostgreSQL.Managing.html | Use Flyway migrations and strict schema boundaries | Aurora can be overkill if traffic stays tiny for long |
| Assessment content and scores | Aurora PostgreSQL tables owned by Spring Boot | Best place for item banks, responses, scoring versions, and assessment snapshots | https://docs.spring.io/spring-boot/docs/current/reference/, https://docs.spring.io/spring-data/jpa/reference/ | Store assessment definitions, reverse-key metadata, score normalization rules, and output snapshots as first-class entities | Requires discipline to version scoring rules and translations |
| Knowledge base | Amazon Bedrock Knowledge Bases + Aurora PostgreSQL vector store | Managed RAG workflow and AWS-native vector-store path | https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base.html, https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/AuroraPostgreSQL.quickcreatekb.html | Keep curated evidence dated and separately governed from user truth | Retrieval quality depends on content curation, chunking, and refresh discipline |
| Object storage | Amazon S3 | Durable artifact and content storage | https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html | Use separate buckets/prefixes for uploads, reports, and market-ingestion artifacts | Needs tight lifecycle, encryption, and access policies |
| Conversational memory | DynamoDB (optional) | Good fit for lightweight session memory and check-in state without overloading relational entities | https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Introduction.html | Keep it limited to chat/session continuity and cache-like state | Easy to let ephemeral memory leak into canonical profile truth if boundaries are weak |
| Async jobs | Amazon SQS + Amazon EventBridge | Reliable decoupling and scheduled refreshes | https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/welcome.html, https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-what-is.html | Use DLQs and idempotent consumers | Event choreography can become opaque without tracing |
| Secrets | AWS Secrets Manager + AWS KMS | Standard secrets handling and encryption | https://docs.aws.amazon.com/secretsmanager/latest/userguide/intro.html | Centralize service secrets and rotate where possible | Cost and permissions sprawl if unmanaged |
| Observability | CloudWatch + AgentCore Observability + Spring Actuator/Micrometer | End-to-end API, queue, and agent visibility | https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/what_is_cloud_watch.html, https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/AgentCore-Agents.html | Standardize correlation IDs across Spring and Python | AI traces can become noisy and costly |
| Infrastructure as code | AWS CDK | Strong AWS-native infra authoring with reusable constructs | https://docs.aws.amazon.com/cdk/v2/guide/home.html | TypeScript is the pragmatic CDK choice even with Java/Python app services | Adds another language lane to the team |

## Recommended Application Dependencies

### Spring Boot service

- `spring-boot-starter-web`
- `spring-boot-starter-validation`
- `spring-boot-starter-security`
- `spring-boot-starter-oauth2-resource-server`
- `spring-boot-starter-data-jpa`
- `spring-boot-starter-actuator`
- `flyway-core`
- PostgreSQL JDBC driver
- Optional scoring/math helpers only if genuinely needed; prefer plain Java logic for deterministic assessment scoring
- AWS SDK for Java v2 modules you actually use:
  - S3
  - SQS
  - EventBridge
  - Secrets Manager
  - Bedrock Runtime if the backend needs direct model access

### Python agent service/runtime

- `strands-agents`
- `boto3`
- `pydantic`
- `tenacity`
- `structlog` or standard structured logging
- `opentelemetry-sdk`
- DynamoDB SDK usage only if chat/session memory is enabled
- `fastapi` and `uvicorn` only if you run the agent on ECS/Fargate rather than AgentCore direct runtime

## Agent Architecture Recommendation

Use one supervisor plus specialist agents.

Recommended graph:

1. `supervisor_router`
2. `assessment_interpreter`
3. `career_matcher`
4. `market_intelligence`
5. `learning_path_planner`
6. `resume_coach` when CV input exists
7. `response_qa_safety`

Recommended tool surface:

- `get_user_profile`
- `get_assessment_definition`
- `get_assessment_snapshot`
- `get_resume_summary`
- `search_market_evidence`
- `get_role_taxonomy`
- `save_recommendation_package`
- `schedule_followup_checkin`

Recommendation:

- The supervisor should not invent data access paths.
- The supervisor should call approved tools and specialist agents only.
- The QA/safety stage should be mandatory before saving the final report.

## CV Ingestion Strategy

- The platform should not assume Textract is required for every uploaded CV.
- Preferred extraction order for the MVP:
  1. Detect whether the uploaded file is a text-based PDF.
  2. If text is directly extractable with acceptable quality, parse locally without OCR.
  3. If the file is scanned, image-based, or low-quality, fall back to Amazon Textract.
  4. Normalize extracted text into structured resume fields and a `resume_summary` snapshot.
- Textract should be treated as a document-extraction layer, not a skill-inference layer.
- The system should cache extraction results keyed by file hash so the same CV is not reprocessed unnecessarily.
- Use lighter extraction paths by default and only call heavier Textract analysis modes when layout understanding is actually needed.
## Alternatives Rejected

| Alternative | Why rejected now |
| --- | --- |
| One Spring Boot service doing all AI orchestration directly | Too much prompt/orchestration logic mixed into the domain layer |
| Full microservices from day one | Adds too much operational complexity before validating the product |
| Lambda-only core backend | Possible, but less natural for a rich Java backend and streaming/interactive flows |
| MBTI-only advisory engine | Product differentiation and trust would be too weak |
| EKS for the initial platform | Powerful but unnecessary operational overhead for MVP |

## External AI Assets Policy

- Official and auditable sources should remain the production backbone:
  - O*NET occupation structure and descriptor data
  - IPIP or O*NET-derived assessment content where licensing permits
  - curated market evidence and internal scoring outputs
- Public datasets and public model checkpoints should be used selectively for:
  - bootstrapping role-taxonomy aliases or FAQ content
  - offline evaluation and baseline experiments
  - optional Vietnamese NLP support such as embeddings, NER, or sentiment
- Public text-to-personality models should not be treated as the authoritative psychometric engine.
- Synthetic career-mapping datasets may help demos or tests, but they should not define production recommendation weights.
- For the current architecture, local embedding models are optional if Bedrock Knowledge Bases remain the primary retrieval layer.
- The detailed per-resource assessment lives in [ai-resource-evaluation.md](./ai-resource-evaluation.md).
- The concrete per-agent tool mapping lives in [subagent-tools-spec.md](./subagent-tools-spec.md).
## Integration Notes

- The Spring backend should own IDs, workflow states, and final stored recommendation packages.
- The Spring backend should also own item banks, assessment sessions, scoring versions, and normalized score snapshots.
- The agent runtime should fetch only the context it needs for a job.
- Market evidence should be chunked, versioned, and date-stamped before retrieval.
- Recommendation records should store:
  - model/provider metadata
  - source timestamps
  - agent-flow version
  - evaluation status
- Assessment records should store:
  - assessment version
  - item-bank version
  - locale/translation version
  - scoring method version
  - confidence or completeness markers when the assessment is partial
- Use asynchronous job IDs so the frontend can poll or subscribe to recommendation status.

## Cost and Lock-In Notes

- Bedrock and AgentCore increase AWS affinity, but Strands reduces some model lock-in because the agent code can swap providers more easily than a platform-specific orchestration stack.
- ECS Fargate is cheaper to operate than EKS for a small team, but still requires right-sizing and idle-cost discipline.
- Aurora is a premium relational option; acceptable if you expect growth and want operational simplicity, but revisit if the product remains very small for an extended period.
- AgentCore Runtime pricing is consumption-based, which aligns well with bursty agent workloads and I/O-heavy sessions.

## Implementation Notes

- Start with web-first, not mobile-first.
- Start with graduates and early-career switchers, not every segment.
- Start with curated evidence rather than broad uncontrolled crawling.
- Keep the first release to one Spring bounded context and one agent bounded context.
- Build the recommendation pipeline so it can degrade gracefully:
  - No CV available
  - No fresh market data available
  - Partial assessment available
