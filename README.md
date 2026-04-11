# Career DNA Vietnam POC Scaffold

This scaffold now targets the approved `occupation-first`, `deterministic-first` MVP baseline for Career DNA Vietnam.

What it includes:
- versioned assessment fixtures for `RIASEC`, `Big Five`, and `EQ-style SJT`
- deterministic scoring and normalization
- occupation-first ranking keyed by `onet_soc_code`
- explicit `interest_fit`, `work_fit`, `market_fit`, and version metadata in the output contract
- local FastAPI app and CLI for testing the deterministic path
- resource bootstrap scripts for fixture and metadata preparation

What is explicitly deferred from deterministic v1:
- major mapping or university-program mapping in the primary runtime path
- agentic AI in the critical path
- free-form LLM psychometric scoring
- RAG-driven reranking before the deterministic occupation engine is stable

Source-of-truth docs:
- `docs/decisions/adr-occupation-first-deterministic-v1.md`
- `docs/architecture/occupation-scoring-contract.md`

Quick start:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e .[dev]
career-dna-poc demo
career-dna-poc serve --reload
pytest
```

Useful commands:

```bash
career-dna-poc score data/fixtures/sample_user_responses.json
career-dna-poc recommend data/fixtures/sample_user_responses.json
career-dna-poc bootstrap-resources --metadata-only
```

Environment:
- `AWS_REGION` for optional AWS integrations
- `BEDROCK_MODEL_ID` for later-phase explanation experiments, not the deterministic critical path
- `KAGGLE_USERNAME` and `KAGGLE_KEY` if you want Kaggle downloads
