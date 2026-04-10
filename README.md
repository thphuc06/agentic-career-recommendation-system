# Career DNA Vietnam POC Scaffold

This scaffold implements the approved `major-first`, `deterministic-first` reference pipeline for the Career DNA Vietnam launch wedge.

What it includes:
- versioned assessment fixtures for `RIASEC`, `Big Five`, and `EQ-style SJT`
- deterministic scoring and normalization
- major taxonomy and major-fit ranking
- multi-agent-ready orchestration stubs
- optional Bedrock explanation adapter
- resource bootstrap scripts for Hugging Face and Kaggle metadata or downloads
- FastAPI app and CLI for local testing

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
- `AWS_REGION` for Bedrock access
- `BEDROCK_MODEL_ID` to enable Bedrock-generated explanations
- `KAGGLE_USERNAME` and `KAGGLE_KEY` if you want Kaggle downloads
