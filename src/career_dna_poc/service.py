from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from jinja2 import Environment, FileSystemLoader, select_autoescape

from .config import ROOT_DIR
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


TEMPLATE_DIR = ROOT_DIR / "src" / "career_dna_poc" / "templates"
STATIC_DIR = ROOT_DIR / "src" / "career_dna_poc" / "static"

app = FastAPI(title="Career DNA Vietnam POC", version="0.1.0")

# Mount static files if they exist
if STATIC_DIR.is_dir():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Jinja2 environment for manual rendering
_jinja_env = Environment(
    loader=FileSystemLoader(str(TEMPLATE_DIR)),
    autoescape=select_autoescape(),
    enable_async=False,
) if TEMPLATE_DIR.is_dir() else None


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
    return {
        "recommendation_draft": draft.model_dump(mode="json"),
        "qa_verdict": qa.model_dump(mode="json"),
    }


# ---------------------------------------------------------------------------
# UI Endpoints
# ---------------------------------------------------------------------------

def _render_template(name: str, context: dict) -> HTMLResponse:
    if _jinja_env is None:
        return HTMLResponse("<h1>UI templates not available</h1>")
    template = _jinja_env.get_template(name)
    return HTMLResponse(template.render(context))


@app.get("/", response_class=HTMLResponse)
async def ui_index() -> HTMLResponse:
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/assessment?mode=demo")


@app.get("/assessment", response_class=HTMLResponse)
async def ui_assessment(mode: str = "demo") -> HTMLResponse:
    definitions = load_assessment_definitions()
    ui_assessments = {
        k: v.model_dump(mode="json") for k, v in definitions.items()
    }
    return _render_template("assessment.html", {
        "assessments": ui_assessments,
        "mode": mode,
    })


@app.post("/submit", response_class=HTMLResponse)
async def ui_submit(request: Request) -> HTMLResponse:
    form = await request.form()

    # Parse form data into AssessmentSubmission
    responses = []
    for key, value in form.items():
        if key.startswith("answer_") and value:
            item_id = key.replace("answer_", "")
            try:
                responses.append({"item_id": item_id, "value": int(value)})
            except (ValueError, TypeError):
                continue

    locale = form.get("locale", "vi-VN")
    submission = AssessmentSubmission(
        user_id=form.get("user_id", "web-user"),
        locale=locale,
        responses=responses,
    )

    draft, qa = run_pipeline(submission)

    # Get top-K occupations
    top_k = 10
    candidates = draft.occupation_fit_candidate_list.candidates[:top_k]
    candidate_dicts = [c if isinstance(c, dict) else c.model_dump(mode="json") for c in candidates]

    return _render_template("results.html", {
        "draft": draft.model_dump(mode="json"),
        "qa": qa.model_dump(mode="json"),
        "candidates": candidate_dicts,
        "top_k": top_k,
    })
