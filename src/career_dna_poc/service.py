from __future__ import annotations

from fastapi import FastAPI

from .fixtures import load_assessment_definitions, load_major_taxonomy, load_market_evidence, load_resource_manifest
from .pipeline import run_pipeline
from .schemas import AssessmentSubmission


app = FastAPI(title="Career DNA Vietnam POC", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/assessment-definitions")
def assessment_definitions() -> dict[str, object]:
    definitions = load_assessment_definitions()
    return {key: value.model_dump(mode="json") for key, value in definitions.items()}


@app.get("/major-taxonomy")
def major_taxonomy() -> list[dict[str, object]]:
    return [item.model_dump(mode="json") for item in load_major_taxonomy()]


@app.get("/resource-manifest")
def resource_manifest() -> list[dict[str, object]]:
    return [item.model_dump(mode="json") for item in load_resource_manifest()]


@app.get("/market-evidence")
def market_evidence() -> list[dict[str, object]]:
    return [item.model_dump(mode="json") for item in load_market_evidence()]


@app.post("/recommend")
def recommend(submission: AssessmentSubmission) -> dict[str, object]:
    draft, qa = run_pipeline(submission)
    return {
        "recommendation_draft": draft.model_dump(mode="json"),
        "qa_verdict": qa.model_dump(mode="json"),
    }
