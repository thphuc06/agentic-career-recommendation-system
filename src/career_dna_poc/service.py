from __future__ import annotations

from fastapi import FastAPI

from .fixtures import (
    load_assessment_definitions,
    load_occupation_market_evidence,
    load_occupation_catalog,
    load_occupation_interest_profiles,
    load_occupation_workfit_profiles,
    load_resource_manifest,
)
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


@app.get("/occupations")
def occupations() -> dict[str, object]:
    return load_occupation_catalog().model_dump(mode="json")


@app.get("/occupation-interest-profiles")
def occupation_interest_profiles() -> dict[str, object]:
    return load_occupation_interest_profiles().model_dump(mode="json")


@app.get("/occupation-workfit-profiles")
def occupation_workfit_profiles() -> dict[str, object]:
    return load_occupation_workfit_profiles().model_dump(mode="json")


@app.get("/resource-manifest")
def resource_manifest() -> list[dict[str, object]]:
    return [item.model_dump(mode="json") for item in load_resource_manifest()]


@app.get("/market-evidence")
def market_evidence() -> dict[str, object]:
    return load_occupation_market_evidence().model_dump(mode="json")


@app.post("/recommend")
def recommend(submission: AssessmentSubmission) -> dict[str, object]:
    draft, qa = run_pipeline(submission)
    recommendation_payload = draft.model_dump(mode="json")
    recommendation_payload["major_fit_candidate_list"] = {
        "artifact_type": "major_fit_candidate_list",
        "candidates": [
            {
                "major_id": candidate["onet_soc_code"],
                "cluster_name": candidate["title"],
                "interest_fit": candidate["interest_fit"],
                "work_style_fit": candidate["work_fit"],
                "market_fit": candidate["market_fit"],
                "overall_score": candidate["overall_score"],
                "supporting_role_families": candidate["supporting_role_families"],
                "rationale": candidate["rationale"],
            }
            for candidate in recommendation_payload["occupation_fit_candidate_list"]["candidates"]
        ],
    }
    return {
        "recommendation_draft": recommendation_payload,
        "qa_verdict": qa.model_dump(mode="json"),
    }
