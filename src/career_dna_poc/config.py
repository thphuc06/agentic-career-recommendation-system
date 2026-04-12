from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel


ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data"
FIXTURE_DIR = DATA_DIR / "fixtures"
RESOURCE_DIR = DATA_DIR / "resources"
EXTERNAL_DIR = DATA_DIR / "external"


class Settings(BaseModel):
    aws_region: str = os.getenv("AWS_REGION", "us-east-1")
    bedrock_model_id: str | None = os.getenv("BEDROCK_MODEL_ID")
    use_bedrock_explanations: bool = os.getenv("USE_BEDROCK_EXPLANATIONS", "0") == "1"
    resource_manifest_path: Path = RESOURCE_DIR / "resource_manifest.yaml"
    assessments_path: Path = FIXTURE_DIR / "assessment_definitions.yaml"
    occupation_catalog_path: Path = FIXTURE_DIR / "occupation_catalog.yaml"
    occupation_interest_profiles_path: Path = FIXTURE_DIR / "occupation_interest_profiles.yaml"
    occupation_workfit_profiles_path: Path = FIXTURE_DIR / "occupation_workfit_profiles.yaml"
    market_evidence_path: Path = FIXTURE_DIR / "occupation_market_evidence.yaml"

    # Generated artifact paths (preferred when available)
    generated_dir: Path = DATA_DIR / "generated"
    generated_assessments_path: Path | None = None
    generated_catalog_path: Path = DATA_DIR / "generated" / "occupation_catalog.yaml"
    generated_interests_path: Path = DATA_DIR / "generated" / "occupation_interest_profiles.yaml"
    generated_workfit_path: Path = DATA_DIR / "generated" / "occupation_workfit_profiles.yaml"

    # UI settings
    ui_enabled: bool = os.getenv("ENABLE_UI", "1") == "1"
    default_assessment_mode: str = os.getenv("DEFAULT_ASSESSMENT_MODE", "demo")  # demo | extended
    top_k: int = int(os.getenv("TOP_K", "10"))


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
