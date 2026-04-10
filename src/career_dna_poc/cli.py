from __future__ import annotations

import json
from pathlib import Path

import typer
import uvicorn

from .bootstrap_resources import bootstrap_resources
from .config import FIXTURE_DIR
from .pipeline import run_pipeline
from .schemas import AssessmentSubmission


app = typer.Typer(no_args_is_help=True)


def _load_submission(path: Path) -> AssessmentSubmission:
    return AssessmentSubmission.model_validate_json(path.read_text(encoding="utf-8"))


def _render_recommendation(path: Path) -> str:
    draft, qa = run_pipeline(_load_submission(path))
    return json.dumps({"recommendation_draft": draft.model_dump(mode="json"), "qa_verdict": qa.model_dump(mode="json")}, indent=2)


@app.command()
def demo() -> None:
    fixture = FIXTURE_DIR / "sample_user_responses.json"
    typer.echo(_render_recommendation(fixture))


@app.command()
def score(path: Path) -> None:
    draft, _ = run_pipeline(_load_submission(path))
    typer.echo(draft.deterministic_snapshot.model_dump_json(indent=2))


@app.command()
def recommend(path: Path) -> None:
    typer.echo(_render_recommendation(path))


@app.command("bootstrap-resources")
def bootstrap_resources_command(metadata_only: bool = typer.Option(True, help="Only pull metadata and cards")) -> None:
    typer.echo(json.dumps(bootstrap_resources(metadata_only=metadata_only), indent=2))


@app.command()
def serve(host: str = "127.0.0.1", port: int = 8000, reload: bool = False) -> None:
    uvicorn.run("career_dna_poc.service:app", host=host, port=port, reload=reload)
