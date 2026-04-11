from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from .config import get_settings
from .schemas import (
    AssessmentDefinition,
    MajorTaxonomyEntry,
    MarketEvidenceEntry,
    OccupationCatalogFixture,
    OccupationInterestProfileFixture,
    OccupationMarketEvidenceFixture,
    OccupationWorkFitFixture,
    ResourceSpec,
)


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


def load_occupation_catalog() -> OccupationCatalogFixture:
    settings = get_settings()
    raw = _load_yaml(settings.occupation_catalog_path)
    return OccupationCatalogFixture.model_validate(raw)


def load_occupation_interest_profiles() -> OccupationInterestProfileFixture:
    settings = get_settings()
    raw = _load_yaml(settings.occupation_interest_profiles_path)
    return OccupationInterestProfileFixture.model_validate(raw)


def load_occupation_workfit_profiles() -> OccupationWorkFitFixture:
    settings = get_settings()
    raw = _load_yaml(settings.occupation_workfit_profiles_path)
    return OccupationWorkFitFixture.model_validate(raw)


def load_occupation_market_evidence() -> OccupationMarketEvidenceFixture:
    settings = get_settings()
    raw = _load_yaml(settings.market_evidence_path)
    return OccupationMarketEvidenceFixture.model_validate(raw)


def load_market_evidence() -> list[MarketEvidenceEntry]:
    return [
        MarketEvidenceEntry(
            major_id=entry.onet_soc_code,
            geography=entry.geography,
            demand_signal=entry.demand_signal,
            salary_signal=entry.salary_signal,
            freshness_score=entry.freshness_score,
            citations=entry.citations,
        )
        for entry in load_occupation_market_evidence().entries
    ]


def load_major_taxonomy() -> list[MajorTaxonomyEntry]:
    catalog = load_occupation_catalog()
    interest_fixture = load_occupation_interest_profiles()
    workfit_fixture = load_occupation_workfit_profiles()

    interest_index = {entry.onet_soc_code: entry for entry in interest_fixture.entries}
    workfit_index = {entry.onet_soc_code: entry for entry in workfit_fixture.entries}

    taxonomy = []
    for occupation in catalog.occupations:
        interest_entry = interest_index.get(occupation.onet_soc_code)
        if interest_entry is None:
            continue
        workfit_entry = workfit_index.get(occupation.onet_soc_code)
        taxonomy.append(
            MajorTaxonomyEntry(
                major_id=occupation.onet_soc_code,
                cluster_name=occupation.title,
                aliases=[occupation.title],
                interest_profile=interest_entry.interest_profile,
                work_style_profile=workfit_entry.work_style_profile if workfit_entry else {},
                eq_profile=workfit_entry.eq_profile if workfit_entry else {},
                related_role_families=occupation.related_role_families,
            )
        )
    return taxonomy


def load_resource_manifest() -> list[ResourceSpec]:
    settings = get_settings()
    raw = _load_yaml(settings.resource_manifest_path)
    return [ResourceSpec.model_validate(item) for item in raw["resources"]]
