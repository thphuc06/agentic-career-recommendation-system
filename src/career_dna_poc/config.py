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


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
