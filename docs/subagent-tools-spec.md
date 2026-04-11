# Career DNA Vietnam Platform Subagent Tool Mapping Spec

> Superseded-for-v1 note: this document is now a later-phase tool-mapping reference. Deterministic v1 ranking is occupation-first and does not depend on agentic orchestration, major-first ranking, or a major bridge in the critical path.

Log date: April 8, 2026

See also:
- [Project Plan](./project-plan.md)
- [Tech Stack](./tech-stack.md)
- [Agent Architecture](./agent-architecture.md)
- [AI Resource Evaluation](./ai-resource-evaluation.md)
- [Research Links](./research-links.md)

## Purpose

This document maps the chosen datasets, models, and official sources into concrete tools, services, and workflows for the Career DNA Vietnam platform.

It answers five implementation questions:

- which agent or subsystem should use each resource
- whether the resource belongs in production, prototype, or research only
- what tool contract should expose the capability
- what output artifact is expected from each tool
- why the boundary exists and what result we should expect

## Core Rules

- Production source of truth must remain official, auditable, and versioned.
- Deterministic baseline scoring must stay outside free-form LLM reasoning.
- Bounded model scoring may participate in MVP as `POC-production`, but only with explicit comparison against the deterministic baseline.
- Public text-to-personality datasets and checkpoints should not be silently promoted to mature psychometric truth without evaluation hardening.
- Synthetic or tiny career datasets may help demos and unit tests, but they must not define production recommendation weights.
- Every online tool must return a typed artifact that can be logged, validated, and versioned.

## Runtime Lanes

| Lane | Runs where | Main purpose | Typical assets | Notes |
| --- | --- | --- | --- | --- |
| Domain API lane | Spring Boot + AgentCore Gateway | Profiles, assessments, scoring, recommendation persistence, admin actions | internal tables, O*NET-derived tables, curated evidence metadata | This is the authoritative business lane |
| Knowledge retrieval lane | Bedrock Knowledge Bases + curated S3 content | Market evidence retrieval with source and date filtering | curated Vietnam evidence, O*NET-derived role docs, FAQ seed docs | Use citations and metadata filters by default |
| Resume extraction lane | Spring worker + local parsers + Textract fallback | Resume text extraction, normalization, and `resume_summary` creation | local PDF parsers, Textract | Later-phase lane for the current launch wedge; cost-aware path: text first, OCR only if needed |
| Optional local NLP lane | Python service or batch worker | Vietnamese NER, classification, embeddings if self-hosted models are needed | PhoBERT, multilingual-e5-base, optional vietnamese-sbert | Only needed if Bedrock-managed retrieval is not enough |
| Research and evaluation lane | notebooks, offline jobs, one-off experiments | Baselines, evaluation, taxonomy bootstrap, synthetic data checks | Kaggle/HF public datasets and experimental checkpoints | Never trusted as user-facing truth by default |

## Canonical Typed Artifacts

These artifacts should exist as explicit contracts between services and agents.

| Artifact | Produced by | Consumed by | Purpose |
| --- | --- | --- | --- |
| `assessment_definition` | Spring assessment service | Psychometric Agent, frontend | Versioned item-bank and answer-option definition |
| `deterministic_assessment_snapshot` | Spring scoring engine | Supervisor, Model Scoring lane, Matching logic | Deterministic audit baseline |
| `model_scoring_snapshot` | Bounded model scoring lane | Supervisor, arbitration logic, recommendation path | POC-production model scoring output |
| `scoring_diff` | Spring arbitration layer | Supervisor, QA, evaluation lane | Baseline-vs-model comparison |
| `scoring_arbitration_verdict` | Spring arbitration layer | Supervisor, persistence layer | Decides how scoring outputs influence the recommendation |
| `resume_summary` | Resume extraction pipeline | Skill Inventory Agent, Supervisor, Matching logic | Structured CV snapshot |
| `major_fit_candidate_list` | Major-fit engine | Supervisor, Roadmap Agent, later role bridge | Ranked major clusters with fit components |
| `market_evidence_snapshot` | Market retrieval layer | Supervisor, Roadmap Agent, Chat Agent, QA | Cited and date-stamped evidence bundle |
| `recommendation_draft` | Supervisor + Roadmap flow | Policy and QA Agent | Draft recommendation package |
| `qa_verdict` | Policy and QA Agent | Supervisor, persistence layer | Release decision and findings |
| `followup_refresh_package` | Check-in flow | user app, persistence layer | Updated guidance package |
| `b2b_matching_report` | Matching Agent + deterministic fit logic | B2B consumers | Candidate-vs-role fit report |

## Deterministic Support Services

The current architecture benefits from making these services explicit even if they are implemented inside one Spring Boot service.

| Service | Owner | Why deterministic |
| --- | --- | --- |
| `assessment_scoring_service` | Spring Boot | Psychometric scores must be stable, auditable, and versioned |
| `scoring_arbitration_service` | Spring Boot | Model scoring must be compared against a deterministic baseline with explicit fallback rules |
| `major_fit_engine` | Spring Boot | Ranking major clusters should be explainable through component scores |
| `resume_extraction_pipeline` | Spring Boot workers | Extraction quality and cost should be controlled before LLM reasoning |
| `market_evidence_ingestion` | content/admin pipeline | Evidence freshness and governance matter more than model creativity |

## Agent-to-Tool Mapping

### Supervisor Agent

| Aspect | Spec |
| --- | --- |
| Main role | Orchestrate the minimal path, collect artifacts, assemble a draft package |
| Primary tools | `get_user_profile`, `get_assessment_snapshot`, `get_model_scoring_snapshot`, `get_scoring_arbitration_verdict`, `get_major_fit_candidates`, `search_market_evidence`, `get_recommendation_history`, `save_recommendation_package`, `schedule_followup_checkin` |
| Data sources | Aurora user/profile tables, scored baseline snapshots, model scoring snapshots, arbitration verdicts, major-fit engine, and curated evidence |
| External assets used directly | none in production |
| Sync vs async | Mostly sync reads; async write and follow-up scheduling |
| Expected output | `recommendation_draft` with major list, evidence refs, roadmap seed, and confidence notes |
| Why this boundary | Prevents the agent from inventing psychometric or database truth |
| Expected result | Stable orchestration with lower hallucination risk and easier audit |

### Psychometric Agent

| Aspect | Spec |
| --- | --- |
| Main role | Guide the questionnaire UX and collect structured responses |
| Primary tools | `get_assessment_definition`, `start_assessment_session`, `submit_assessment_response`, `complete_assessment_session`, `score_assessment_session`, `get_assessment_snapshot` |
| Data sources | Internal item banks derived from O*NET Interest Profiler, IPIP-based Big Five items, internal EQ-style SJT scenarios |
| External assets used directly | O*NET and IPIP-based item design references |
| Sync vs async | Sync for user-facing sessions |
| Expected output | raw structured responses plus `deterministic_assessment_snapshot` trigger |
| Why this boundary | User-facing conversation can feel natural, but free-form scoring should not happen here |
| Expected result | Clean structured input for both deterministic baseline and bounded model scoring |

### Model Scoring Lane

| Aspect | Spec |
| --- | --- |
| Main role | Produce a bounded `model_scoring_snapshot` from structured responses or bounded derived features |
| Primary tools | `get_assessment_definition`, `get_assessment_snapshot`, `score_model_assessment`, `save_model_scoring_snapshot` |
| Data sources | Structured assessment inputs, approved training/fine-tune lineage, bounded derived features |
| External assets used directly | Current public datasets/models may support POC baselines, but should be labeled `POC-production` unless stronger evidence exists |
| Sync vs async | Sync scoring or short async job, but must remain typed and reproducible |
| Expected output | `model_scoring_snapshot` with confidence, rationale anchors, and model lineage |
| Why this boundary | Supports MVP model scoring without turning free chat into psychometric truth |
| Expected result | A first-class model scoring lane that can be compared against the deterministic baseline |

### Assessment Interpreter

| Aspect | Spec |
| --- | --- |
| Main role | Turn scored dimensions into strengths, preferences, and caution flags |
| Primary tools | `get_assessment_snapshot`, `get_assessment_definition`, `get_assessment_history` |
| Data sources | Internal scored snapshots only |
| External assets used directly | none |
| Sync vs async | Sync |
| Expected output | `capability_profile_summary` suitable for recommendation and explanation |
| Why this boundary | Interpretation can be LLM-assisted, but raw scoring and arbitration must remain explicit |
| Expected result | Better explanation quality without compromising scoring integrity |

### Skill Inventory Agent

| Aspect | Spec |
| --- | --- |
| Main role | Convert CV-derived evidence into structured skill and experience signals |
| Primary tools | `get_cv_artifact`, `detect_resume_format`, `extract_resume_text`, `run_textract_fallback`, `normalize_resume_fields`, `extract_skill_candidates`, `map_skills_to_taxonomy`, `save_resume_summary`, `get_resume_summary` |
| Data sources | S3 CV artifacts, local PDF/text extraction, Textract fallback, internal skill taxonomy |
| External assets used directly | `batuhanmtl/job-skill-set` only for prompt examples or offline evaluation |
| Sync vs async | Async extraction is preferred for larger files; sync reads on completed `resume_summary` |
| Expected output | `resume_summary` with education, experience, skill candidates, languages, certifications, and confidence markers |
| Why this boundary | Raw resume text should be normalized before any downstream reasoning |
| Expected result | Cleaner skill-gap analysis and less duplicated OCR cost |

Current launch-wedge note:
- this agent is not required in launch MVP for `grade-12 major-selection`
- keep the contract for later segments rather than deleting it entirely

### Cognitive Agent

| Aspect | Spec |
| --- | --- |
| Main role | Run optional SJT or reasoning-style evaluation and translate it into bounded signals |
| Primary tools | `get_cognitive_assessment_definition`, `submit_cognitive_response`, `score_cognitive_session`, `get_cognitive_snapshot` |
| Data sources | Internal SJT bank and rubric |
| External assets used directly | none in production |
| Sync vs async | Sync |
| Expected output | `cognitive_snapshot` with rubric scores and confidence notes |
| Why this boundary | Keeps sensitive reasoning signals bounded and non-diagnostic |
| Expected result | Better teamwork, judgment, and self-management signals without using “IQ” as a product gate |

### Major Fit Engine

| Aspect | Spec |
| --- | --- |
| Main role | Produce ranked major candidates before LLM explanation |
| Primary tools | `get_major_fit_candidates`, `get_major_taxonomy`, `get_major_interest_profile`, `get_major_work_style_profile`, `get_major_to_role_crosswalk` |
| Data sources | Major taxonomy, assessed user profile, major-to-role bridge, curated evidence links |
| External assets used directly | `gpriday/job-titles` only as downstream alias/bootstrap support after the major-to-role bridge exists |
| Sync vs async | Sync |
| Expected output | `major_fit_candidate_list` with `interest_fit`, `work_style_fit`, `market_fit`, and overall score |
| Why this boundary | Launch-MVP decisions are about majors first, not final jobs first |
| Expected result | Stable major recommendations that later map to role families rather than pretending to predict a final job title immediately |

### Market Agent

| Aspect | Spec |
| --- | --- |
| Main role | Retrieve cited labor-market evidence for major-linked occupational families, regions, salaries, and trends |
| Primary tools | `search_market_evidence`, `get_major_market_snapshot`, `retrieve_role_salary_signals`, `retrieve_role_demand_signals`, `get_official_stat_reference` |
| Data sources | retrieval adapter over curated S3 evidence, optional Bedrock Knowledge Bases integration, internal metadata filters, NSO Vietnam sources, and major-to-role crosswalk data |
| External assets used directly | `Pradeep016/career-guidance-qa-dataset` only after human review as FAQ or explainer seed content |
| Sync vs async | Sync retrieval; async ingestion and refresh |
| Expected output | `market_evidence_snapshot` with citation IDs, source dates, geography tags, and freshness score |
| Why this boundary | Market claims must be grounded and date-stamped |
| Expected result | Recommendation outputs with much stronger trust and reviewability |

### Roadmap Agent

| Aspect | Spec |
| --- | --- |
| Main role | Convert major candidates and evidence into a 3-6-12 month action plan |
| Primary tools | `get_major_fit_candidates`, `get_market_evidence_snapshot`, `get_assessment_snapshot`, `get_model_scoring_snapshot`, `save_action_plan_draft` |
| Data sources | Major candidate list, evidence bundle, user profile, and optional content templates |
| External assets used directly | none required in production |
| Sync vs async | Sync |
| Expected output | `action_plan_draft` with milestones, skill gaps, assumptions, and sequencing |
| Why this boundary | Roadmaps should adapt to evidence and fit scores rather than being generic LLM output |
| Expected result | More actionable plans and clearer rationale for each milestone |

### Policy and QA Agent

| Aspect | Spec |
| --- | --- |
| Main role | Block unsupported claims and unsafe framing before release |
| Primary tools | `validate_citations`, `validate_claims`, `validate_sensitive_language`, `validate_output_schema`, `save_qa_verdict` |
| Data sources | Draft recommendation package, citation metadata, policy rules, output schema |
| External assets used directly | none |
| Sync vs async | Sync gate |
| Expected output | `qa_verdict` with pass/fail, issues, severities, and remediation hints |
| Why this boundary | This product is sensitive and must not overclaim about careers or psychometrics |
| Expected result | Fewer hallucinated salary claims, fewer deterministic life-outcome statements |

### Chat Agent

| Aspect | Spec |
| --- | --- |
| Main role | Ongoing conversational assistant over saved plans, FAQ content, and retrieved evidence |
| Primary tools | `get_user_context_bundle`, `retrieve_faq_answers`, `search_market_evidence`, `get_saved_plan`, `save_chat_memory` |
| Data sources | Saved recommendation packages, FAQ seed content, market evidence, optional DynamoDB memory |
| External assets used directly | `Pradeep016/career-guidance-qa-dataset` as reviewed FAQ seed set; optional Vietnamese NLP models for classification or retrieval |
| Sync vs async | Sync |
| Expected output | `chat_reply_package` with answer text, evidence refs if needed, and escalation recommendation |
| Why this boundary | Chat should reuse saved truth and approved knowledge, not improvise psychometric scoring |
| Expected result | Better multilingual support and follow-up guidance without corrupting user profile truth |

### Check-in Agent

| Aspect | Spec |
| --- | --- |
| Main role | Refresh plans after time passes or user progress changes |
| Primary tools | `get_previous_plan`, `get_latest_assessment_snapshot`, `get_model_scoring_snapshot`, `get_major_fit_candidates`, `search_market_evidence`, `save_followup_package`, `schedule_followup_checkin` |
| Data sources | Existing recommendation history, updated market evidence, and latest user profile artifacts |
| External assets used directly | none |
| Sync vs async | Async trigger, sync substeps |
| Expected output | `followup_refresh_package` with changed risks, changed demand signals, and updated milestones |
| Why this boundary | Follow-up is a refresh workflow, not a brand-new recommendation from scratch |
| Expected result | Better retention and a visible sense of progress |

### Matching Agent for B2B

| Aspect | Spec |
| --- | --- |
| Main role | Compare a candidate profile to a job description for later B2B workflows |
| Primary tools | `get_job_description`, `parse_job_requirements`, `get_candidate_profile_bundle`, `compute_b2b_fit_components`, `save_b2b_matching_report` |
| Data sources | JD parsing, candidate assessment snapshot, resume summary, role requirement profile |
| External assets used directly | `0xnbk/resume-ats-score-v1-en` for later offline evaluation only |
| Sync vs async | Sync scoring, async batch reporting possible |
| Expected output | `b2b_matching_report` with fit component scores and wording reviewed by QA |
| Why this boundary | Employer screening has different legal and product constraints than B2C guidance |
| Expected result | A clean future extension path without polluting the B2C recommendation workflow |

## External Resource to Integration Map

| Resource | Integration target | Lane | Apply now? | Why apply | Expected result |
| --- | --- | --- | --- | --- | --- |
| O*NET Interest Profiler and O*NET occupation data | Assessment bank design, major-to-role bridge, downstream market context | Domain API lane | Yes | Official and structurally aligned with career matching when used as supporting role evidence | Stronger explainability and crosswalk support |
| IPIP / IPIP-NEO references | Big Five questionnaire design and scoring validation | Domain API lane + research lane | Yes | Open and compatible with deterministic scoring design | Better item-bank design and test coverage |
| `tunguz/big-five-personality-test` | Scoring validation and test fixtures | Research lane | Yes | Large response dataset helps validate scoring mechanics | Better confidence in scoring implementation |
| `edersoncorbari/ipip-neo-big-five-personality-120-item-original` | Facet-aware Big Five reference and offline validation | Research lane | Yes | Useful for richer internal experiments and scoring checks | Better future path to facet analytics |
| `jingjietan/essays-big5` | Text-to-Big-Five proof-of-feasibility corpus | Research lane | Yes, for POC only | Good starting corpus for a bounded model-scoring lane benchmark | Faster feasibility proof for text-informed scoring |
| `jingjietan/pandora-big5` | Larger social-text Big Five benchmark | Research lane | Yes, for POC only | Useful stress test for bounded model scoring beyond tiny corpora | Better confidence that a model-scoring lane can generalize beyond one small dataset |
| `vladinc/bigfive-regression-model` | Public baseline model for essay-to-Big-Five scoring | Research lane | Yes, for POC only | Lets the team compare custom training against an existing public baseline quickly | Faster benchmark loop before investing in fine-tuning |
| `gpriday/job-titles` | Title alias bootstrap and canonicalization | Domain API lane after review | Yes | Speeds up role normalization and search | Cleaner title search and easier crosswalk work |
| `Pradeep016/career-guidance-qa-dataset` | FAQ seed content and role explainers after review | Knowledge retrieval lane | Yes, with review | Useful seed content for chatbot and role education | Faster FAQ build-out |
| `vinai/phobert-base` | Vietnamese NER or classification service if needed | Optional local NLP lane | Yes, optional | Strong Vietnamese backbone if self-hosted NLP is needed | Better Vietnamese extraction and classification |
| `intfloat/multilingual-e5-base` | Local embedding service if custom retrieval stack is needed | Optional local NLP lane | Yes, optional | Best cross-lingual retrieval candidate in current stack | Better EN-VI semantic matching |
| `keepitreal/vietnamese-sbert` | Vietnam-only retrieval alternative | Optional local NLP lane | Later / conditional | Potentially good for Vietnamese-only retrieval | Better VI-only similarity if license and evaluation look good |
| `batuhanmtl/job-skill-set` | Prompt examples and offline skill extraction evaluation | Research lane | Later | Helpful as example data, not as truth | Faster prompt iteration |
| `0xnbk/resume-ats-score-v1-en` | Offline evaluation for B2B fit and resume coach | Research lane | Later | More relevant for employer-facing fit scoring | Better later-phase B2B evaluation |
| `Fatima0923/Automated-Personality-Prediction` | Text-to-personality research baseline | Research lane | No for MVP production | Domain mismatch and psychometric trust issues | Experimental only |
| `jingjietan/kaggle-mbti` | MBTI-from-text experiments or demos | Research lane | No for MVP production | Useful only for side experiments | Experimental only |
| `Minej/bert-base-personality` | Baseline text-to-Big-Five inference | Research lane | No for MVP production | Can show what text inference might do | Experimental only |
| `Arash-Alborz/personality-trait-predictor` | Interview-text personality experiment | Research lane | No for MVP production | Interesting interview framing, but too weak for truth path | Experimental only |
| `nitinsen001/ai-and-career-personality-traits-ocean-mapping` | Demo seed table only | Research lane | No for production | Too narrow and likely synthetic | Demo only |
| `adilshamim8/ai-based-career-recommendation-system` | UI mock data or unit tests | Research lane | No for production | Too small and too synthetic | Demo or test only |
| UIT / VLSP datasets | Vietnamese NLP evaluation tasks | Research lane | Later if access is granted | Valuable but access and task fit are uncertain | Better Vietnamese evaluation if adopted |

## Rollout Plan

### Phase 1: Production-ready MVP

- Deterministic assessment service using O*NET and IPIP-based design
- Bounded model scoring lane labeled `POC-production`
- Major-fit engine and major-to-role crosswalk
- Curated market evidence with metadata-first retrieval and a future semantic-search abstraction
- FAQ bootstrap from reviewed role QA content

### Phase 1.5: Quality and evaluation

- Scoring validation against large public Big Five response datasets
- Baseline-vs-model disagreement analysis
- arbitration threshold tuning
- Improved title normalization using `gpriday/job-titles`
- Evaluate whether local embeddings are needed beyond Bedrock-managed retrieval
- Build offline evaluation harnesses for role-fit and resume parsing quality

### Phase 2: Advanced NLP support

- Optional PhoBERT-based Vietnamese NER or classification
- Optional multilingual-e5 embedding lane if custom retrieval grows valuable
- Sentiment or support analytics if chat volume justifies it

### Phase 2.5: CV and resume-heavy flows

- Optional resume extraction path with local parsing first
- Textract fallback only when later segments justify document ingestion

### Phase 3: Research and product expansion

- Controlled experiments with text-to-personality baselines as side signals only
- B2B matching evaluation with resume-job fit datasets
- Vietnam occupation crosswalk refinement and localized normative data collection

## Immediate Implementation Tasks

1. Add typed tool contracts in Spring Boot for:
   - `get_assessment_definition`
   - `score_assessment_session`
   - `get_assessment_snapshot`
   - `score_model_assessment`
   - `get_model_scoring_snapshot`
   - `get_scoring_arbitration_verdict`
   - `get_major_fit_candidates`
   - `search_market_evidence`
2. Seed internal tables for role aliases and FAQ content using reviewed external data.
3. Create an offline evaluation folder or workflow for:
   - Big Five scoring validation
   - title normalization accuracy
   - resume-summary extraction quality
4. Decide whether embeddings remain Bedrock-managed only or whether a local embedding lane is justified.
5. Label all current model-scoring resources by maturity:
   - `POC-production candidate`
   - `evaluation-only`
   - `research-only`
