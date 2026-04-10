# Career DNA Vietnam Platform AI Resource Evaluation

Log date: April 8, 2026

## Executive Summary

This document evaluates public datasets and pre-trained models that were proposed for the Career DNA Vietnam platform. The goal is not to maximize the number of resources in the stack. The goal is to decide which resources are actually useful for the current architecture.

Key conclusions:

- The MVP should keep official and auditable sources as the source of truth:
  - O*NET for occupation and interest structure
  - IPIP / O*NET item-bank guidance for assessment design
  - curated market evidence for Vietnam
  - internal scored assessment snapshots for user truth
- Public datasets are still useful, but mostly for one of three purposes:
  - bootstrapping a taxonomy or FAQ layer
  - offline evaluation and experiments
  - internal prototype baselines
- Public text-to-personality models should not become production-best-practice psychometric truth in the MVP.
- A bounded model-scoring lane may still be allowed in MVP as `POC-production`, but only if it is compared against a deterministic baseline and labeled as pre-evaluation maturity.
- Vietnamese NLP models are useful for retrieval, NER, sentiment, and chatbot understanding, but they should support the product rather than replace the deterministic baseline without governance.

## Decision Summary

### Recommended for direct MVP use or near-term adoption

- O*NET occupation and interest data
- IPIP and IPIP-NEO materials for Big Five assessment design
- `gpriday/job-titles` for title normalization bootstrap
- `Pradeep016/career-guidance-qa-dataset` for FAQ and chatbot seed content after review and localization
- `vinai/phobert-base` for Vietnamese NER or text classification if self-hosted NLP is needed
- `intfloat/multilingual-e5-base` for multilingual retrieval and semantic matching if local embeddings are used
- `tunguz/big-five-personality-test` and `edersoncorbari/ipip-neo-big-five-personality-120-item-original` for scoring validation and offline experimentation

### Recommended as `POC-production candidate` only

- privately curated or proprietary scoring datasets, if they exist and can be evaluated against the deterministic baseline
- bounded fine-tuned scoring models that emit typed outputs and confidence signals
- `jingjietan/essays-big5` as a public English Big Five text-scoring benchmark for early proof-of-feasibility
- `jingjietan/pandora-big5` as a public Big Five text benchmark when the team wants a larger social-text style corpus
- `vladinc/bigfive-regression-model` as a public reference model for rapid POC baselines, not as mature truth

### Recommended for research, prototyping, or later phases only

- `Fatima0923/Automated-Personality-Prediction` (PANDORA subset)
- `jingjietan/kaggle-mbti`
- `ZoeyShu/User_Profiles_MBTI`
- `Minej/bert-base-personality`
- `Arash-Alborz/personality-trait-predictor`
- `batuhanmtl/job-skill-set`
- `0xnbk/resume-ats-score-v1-en`
- `keepitreal/vietnamese-sbert`
- `uitnlp/UIT-ViSFD` or related Vietnamese sentiment datasets
- UIT / VLSP datasets that require access approval

### Do not treat as production source of truth

- `nitinsen001/ai-and-career-personality-traits-ocean-mapping`
- `adilshamim8/ai-based-career-recommendation-system`

These are acceptable for demos, unit tests, and concept validation, but not for production recommendation logic.

## Evaluation Criteria

Each resource is evaluated against the current project architecture:

- Fit with deterministic assessment and matching logic
- Fit with Vietnamese and multilingual product goals
- Fit with the current AWS-native architecture
- Licensing and governance clarity
- Bias, domain mismatch, or synthetic-data risk

## Dataset Evaluation

| Resource | Verified source facts | Use in project | Feasibility | Expected result | Decision | Why / caveats |
| --- | --- | --- | --- | --- | --- | --- |
| `Fatima0923/Automated-Personality-Prediction` | HF dataset; English; train split about 16k rows; subset of PANDORA Big Five Reddit comments | Experimental free-text personality inference from open-ended answers or chat logs | Medium | A rough Big Five signal from text for offline experiments | Research only | Useful as an experiment baseline, but English Reddit style is a strong mismatch for Vietnamese career counseling and the product should not infer official scores from chat alone |
| `jingjietan/kaggle-mbti` | HF dataset; 8.68k rows; Apache-2.0 on the HF repackaging; based on Kaggle MBTI forum posts | Experimental MBTI-from-text classifier, persona demos, offline analysis of MBTI wording | Medium | A 16-type or 4-axis baseline model for MBTI-style experiments | Research only | Useful for experiments and demos, but MBTI is not the core scoring engine, and forum English data will not transfer cleanly to Vietnamese users |
| `jingjietan/essays-big5` | HF dataset; essay-based English text with Big Five labels; around 2.47k records on current HF card | Train or benchmark an early Big Five text scorer from essays | High for POC | A cleaner text-to-Big-Five benchmark than generic social text for proof-of-feasibility | `POC-production candidate` only | Useful to prove text-to-score feasibility, but still English, essay-style, and not Vietnamese school-major counseling language |
| `jingjietan/pandora-big5` | HF dataset; PANDORA-style Big Five social text dataset on Hugging Face | Larger-scale Big Five text benchmark for research and weak supervision | Medium to high for POC | Better stress test for text-based trait inference than tiny bespoke datasets | `POC-production candidate` only | Bigger than essays datasets, but social-text style and domain mismatch remain strong |
| `tunguz/big-five-personality-test` | Kaggle dataset; 1,015,342 questionnaire responses; license marked as Other on Kaggle | Validate survey scoring logic, test storage model, approximate percentile calculations | High | Better confidence in the mechanics of a Big Five scoring module | Use for scoring validation only | Strong utility for implementation and testing, but it is not Vietnamese normative data and should not be presented as a Vietnam population norm |
| `edersoncorbari/ipip-neo-big-five-personality-120-item-original` | Kaggle dataset; IPIP-120; 619,150 cases; MIT license on Kaggle page | Reference for item structure, reverse scoring, facets, and longer-form Big Five experiments | High | Better item-bank design and a path to facet-level analytics | Use for item-bank reference and offline validation | Very relevant technically, but still a generic dataset rather than a Vietnamese norm source |
| `ZoeyShu/User_Profiles_MBTI` | HF dataset; about 85k user profiles with MBTI labels from PersonalityCafe-style sources on the current HF card | Large-scale MBTI profile-text corpus for experiments or demos | Medium | A larger MBTI text benchmark than classic small forum sets | Research only | Large, but MBTI remains weaker as a scoring core and the social-profile domain is far from the target use case |
| `nitinsen001/ai-and-career-personality-traits-ocean-mapping` | Kaggle dataset; AI/data careers mapped to OCEAN scores; CC0 on current Kaggle page | Seed a prototype OCEAN-to-career table for demos | Low to medium | Fast demo outputs for a narrow set of AI and data roles | Prototype only | Narrow career scope and likely curated or synthetic values; not trustworthy enough to drive production matching |
| `adilshamim8/ai-based-career-recommendation-system` | Kaggle dataset; 200 records; recommendation scores between 0.85 and 0.95; license marked Other | Demo data, UI mocks, quick unit tests | Low | Simple example records for development and demos | Prototype only | Too small and too synthetic for any production recommendation model |
| `batuhanmtl/job-skill-set` | HF dataset; 1,167 rows; English job descriptions and extracted skills; license delegated to original Kaggle source | Prototype skill extraction, prompt examples, skill taxonomy enrichment | Medium | Faster bootstrapping of skill-parsing prompts and examples | Use for prototype/reference | Good for prompt design and examples, but too small and too English-centric to be the main source of role requirements |
| `Pradeep016/career-guidance-qa-dataset` | HF dataset; 1,620 rows; 54 roles; CC BY 4.0 | Seed chatbot FAQ, role explainers, and curated answer templates | High | Faster initial FAQ and role explanation layer | Use with review and localization | Strong for seeding a chatbot or FAQ module, but answers are generic and salary information is global rather than Vietnam-specific |
| `gpriday/job-titles` | HF dataset; 65,248 job titles; source mix of ESCO, O*NET, and OSCA; source licenses vary | Title normalization, alias matching, search expansion, taxonomy bootstrap | High | Better title matching and cleaner role canonicalization | Use | Useful for early taxonomy work and title normalization, but still needs a Vietnam-specific crosswalk and source-license review |
| `0xnbk/resume-ats-score-v1-en` | HF dataset; 6,374 examples; Apache 2.0; English resume-JD ATS scores | Offline scoring baseline for resume-job fit, later B2B matching, resume coach experiments | Medium | A baseline similarity scorer or evaluator for B2B and resume review tasks | Later-phase use | Stronger fit for B2B or resume feedback than for the initial B2C recommendation path; English ATS bias remains a limitation |
| `uitnlp/UIT-ViSFD` and related mirrors | Vietnamese aspect-based sentiment data around smartphone feedback; mirrors exist on HF and SEACrowd | Sentiment on user feedback or support conversations | Medium | Fast sentiment or dissatisfaction detection in Vietnamese | Optional | Useful for support and product analytics, but smartphone review language is not career counseling language |
| UIT / VLSP datasets via UIT NLP Group | Official UIT dataset portal; access and agreements vary by dataset | Vietnamese NER, QA, or other NLP evaluation tasks if approved | Medium | Better Vietnamese entity extraction and QA baselines | Use later if access is obtained | Valuable for Vietnamese NLP quality, but access friction and task mismatch mean this is not the first dependency to operationalize |

## Model Evaluation

| Resource | Verified source facts | Use in project | Feasibility | Expected result | Decision | Why / caveats |
| --- | --- | --- | --- | --- | --- | --- |
| `Minej/bert-base-personality` | HF model; MIT license; outputs five personality scores from English text | Experimental free-text Big Five baseline from essays or long-form answers | Medium | A quick baseline for text-based personality hints | Research only | Useful as an internal experiment, but it should not override deterministic questionnaire scoring or be treated as mature psychometric truth |
| `vladinc/bigfive-regression-model` | HF model; current card says it was trained on `jingjietan/essays-big5` essays | Quick regression baseline for Big Five from essay text | Medium | Fast proof-of-feasibility baseline without full custom training from scratch | `POC-production candidate` only | Good for experimentation speed, but it inherits the same English essay-domain mismatch as the training data |
| `Arash-Alborz/personality-trait-predictor` | HF model; MIT license; DistilBERT + LIWC + Random Forest; predicts low/medium/high; model card reports modest macro F1 | Experimental categorical Big Five hints from interview-like text | Medium | A coarse personality classifier for research on open-ended prompts | Research only | Interesting because it is interview-oriented, but quality is too modest for even POC-production core scoring and it is still English-centric |
| `vinai/phobert-base` | HF model; MIT license; strong Vietnamese transformer backbone | Vietnamese NER, classification, intent detection, text cleanup, support NLP | High | Better Vietnamese-language understanding than generic multilingual baselines on many tasks | Use if self-hosted Vietnamese NLP is needed | This is the safest Vietnamese base model in the list for custom NLP tasks |
| `keepitreal/vietnamese-sbert` | HF sentence-transformers model for Vietnamese semantic search; license not clearly surfaced on the fetched card | Vietnamese-only semantic retrieval, FAQ search, similar-role search | Medium | Good semantic retrieval on Vietnamese-only corpora | Optional / needs license clarification | Promising for Vietnamese-only retrieval, but a clearer-license alternative may be easier to operationalize |
| `intfloat/multilingual-e5-base` | HF model; multilingual; MIT license; 94 languages | Cross-lingual retrieval for English and Vietnamese role data, job descriptions, and evidence | High | Stronger semantic matching across mixed-language corpora | Preferred local embedding baseline | Best fit if the product keeps both English source data and Vietnamese product language in the same retrieval stack |
| `wonrax/phobert-base-vietnamese-sentiment` | HF model; MIT license; sentiment model on Vietnamese e-commerce reviews | User feedback sentiment and frustration detection | Medium | Fast sentiment triage in Vietnamese | Optional | Fine for analytics and support routing, but not central to recommendation quality |

## Recommendations by Project Component

### 1. Deterministic assessment engine

Use:

- O*NET Interest Profiler materials
- IPIP / IPIP-NEO references
- `tunguz/big-five-personality-test`
- `edersoncorbari/ipip-neo-big-five-personality-120-item-original`

Do not use as the authoritative engine:

- `Minej/bert-base-personality`
- `Arash-Alborz/personality-trait-predictor`
- `Fatima0923/Automated-Personality-Prediction`
- `jingjietan/kaggle-mbti`

Reason:

- Assessment scoring needs auditability, versioning, and stable interpretation.
- A bounded model-scoring lane may still be useful for POC-production, but only with baseline comparison and governance.
- Text-inferred personality from weak public resources should stay experimental until that standard is met.

Expected result:

- A reliable scored `assessment_snapshot`
- Easier testing and audit
- Lower legal and trust risk

### 2. Career taxonomy and occupation matching

Use:

- O*NET official data as the main source of truth
- `gpriday/job-titles` as a bootstrap alias dictionary
- `Pradeep016/career-guidance-qa-dataset` for role explainers only after review

Use cautiously:

- `nitinsen001/ai-and-career-personality-traits-ocean-mapping`
- `adilshamim8/ai-based-career-recommendation-system`

Reason:

- Occupation matching should be driven by explicit component scores and official role descriptors.
- Synthetic or tiny career datasets are not strong enough to define role-fit logic.

Expected result:

- Better title normalization
- Faster role page and FAQ seeding
- Lower risk of inventing unsupported role mappings

### 3. Skill extraction and resume analysis

Use:

- `batuhanmtl/job-skill-set` for prompt examples and skill-field prototypes
- `0xnbk/resume-ats-score-v1-en` later for resume-job fit research and B2B scoring experiments

Reason:

- These resources are more useful as examples and evaluators than as universal truth.
- The real production logic still needs internal skill taxonomy, CV parsing, and role requirement mapping.

Expected result:

- Faster initial prompt design for skill extraction
- A usable offline benchmark for later B2B matching work

### 4. Vietnamese NLP and chatbot support

Use:

- `vinai/phobert-base` for Vietnamese classification and NER
- `intfloat/multilingual-e5-base` for multilingual retrieval if self-hosted embeddings are needed
- `keepitreal/vietnamese-sbert` only if the team chooses a Vietnamese-only retrieval lane and license review is satisfied
- `Pradeep016/career-guidance-qa-dataset` as a localized FAQ seed set

Optional:

- `wonrax/phobert-base-vietnamese-sentiment`
- UIT sentiment datasets such as UIT-ViSFD

Reason:

- Vietnamese NLP support is valuable, but it should mainly improve retrieval, entity extraction, and user-support quality.
- It should not replace the assessment engine.

Expected result:

- Better Vietnamese role search and semantic retrieval
- Better intent handling and FAQ search
- Optional sentiment monitoring for chat quality or escalation

## Architecture Fit Notes

These resources fit the current architecture in different ways:

- With the current AWS-native design, official assessment content and occupation logic should stay in Spring Boot and curated data stores.
- If Bedrock Knowledge Bases remain the main RAG path, local embedding models such as `intfloat/multilingual-e5-base` and `keepitreal/vietnamese-sbert` are optional rather than required.
- If the team later builds a custom retrieval stack outside Bedrock Knowledge Bases, `intfloat/multilingual-e5-base` becomes much more valuable.
- Vietnamese transformer models such as PhoBERT are most useful for NER, classification, and support NLP, not for replacing managed Bedrock text generation.

## What to integrate now

Integrate now into product planning and implementation notes:

- `gpriday/job-titles` for title normalization bootstrap
- `Pradeep016/career-guidance-qa-dataset` for reviewed FAQ seed content
- `vinai/phobert-base` for optional Vietnamese NLP tasks
- `intfloat/multilingual-e5-base` as the preferred local embedding option if a custom retrieval stack is needed
- `tunguz/big-five-personality-test` and `edersoncorbari/ipip-neo-big-five-personality-120-item-original` for scoring validation and assessment-engine testing
- `jingjietan/essays-big5` and `jingjietan/pandora-big5` as proof-of-feasibility corpora for a bounded model-scoring lane
- `vladinc/bigfive-regression-model` as a quick public baseline to compare against custom fine-tuned models
- a separate maturity label for any model-scoring lane:
  - `POC-production candidate`
  - `evaluation-only`
  - `research-only`

Keep as research only:

- `Fatima0923/Automated-Personality-Prediction`
- `jingjietan/kaggle-mbti`
- `ZoeyShu/User_Profiles_MBTI`
- `Minej/bert-base-personality`
- `Arash-Alborz/personality-trait-predictor`
- `batuhanmtl/job-skill-set`
- `0xnbk/resume-ats-score-v1-en`

## Open Follow-ups

- Build a Vietnam occupation crosswalk from official Vietnam occupation categories to O*NET role families.
- Decide whether the retrieval layer stays fully Bedrock-managed or whether a local embedding lane is needed.
- Validate Vietnamese translations and localized assessment scenarios before collecting production user data.
- Create a separate `subagent-tools-spec.md` that maps each chosen dataset or model to a concrete tool, service, or offline evaluation workflow.
