from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from .config import get_settings
from .schemas import AssessmentDefinition, MajorTaxonomyEntry, MarketEvidenceEntry, ResourceSpec


def _load_yaml(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def load_assessment_definitions() -> dict[str, AssessmentDefinition]:
    settings = get_settings()
    raw = _load_yaml(settings.assessments_path)
    return {
        item["assessment_id"]: AssessmentDefinition.model_validate(item)
        for item in raw["assessments"]
    }


def load_major_taxonomy() -> list[MajorTaxonomyEntry]:
    settings = get_settings()
    raw = _load_yaml(settings.majors_path)
    return [MajorTaxonomyEntry.model_validate(item) for item in raw["majors"]]


def load_market_evidence() -> list[MarketEvidenceEntry]:
    settings = get_settings()
    raw = _load_yaml(settings.evidence_path)
    return [MarketEvidenceEntry.model_validate(item) for item in raw["entries"]]


def load_resource_manifest() -> list[ResourceSpec]:
    settings = get_settings()
    raw = _load_yaml(settings.resource_manifest_path)
    return [ResourceSpec.model_validate(item) for item in raw["resources"]]

