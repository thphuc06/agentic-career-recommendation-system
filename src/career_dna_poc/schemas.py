from __future__ import annotations

from datetime import datetime, timezone
try:
    from datetime import UTC  # Python 3.11+
except ImportError:
    UTC = timezone.utc  # Python 3.10 fallback
from typing import Literal

from pydantic import BaseModel, Field, field_validator, ConfigDict


RIASEC_DIMENSIONS = ("R", "I", "A", "S", "E", "C")
BIG_FIVE_DIMENSIONS = ("O", "C_big5", "E_big5", "A_big5", "N")
EQ_DIMENSIONS = ("self_awareness", "empathy", "regulation", "conflict_handling")


def _validate_profile_dimensions(profile: dict[str, float], expected: tuple[str, ...], label: str) -> dict[str, float]:
    missing = [dimension for dimension in expected if dimension not in profile]
    extra = [dimension for dimension in profile if dimension not in expected]
    if missing or extra:
        issues = []
        if missing:
            issues.append(f"missing={missing}")
        if extra:
            issues.append(f"extra={extra}")
        raise ValueError(f"{label} dimensions invalid ({', '.join(issues)})")
    for dimension, value in profile.items():
        if not 0 <= value <= 1:
            raise ValueError(f"{label} dimension '{dimension}' must be between 0 and 1")
    return profile


class AnswerOption(BaseModel):
    value: int
    label: str


class AssessmentItem(BaseModel):
    model_config = ConfigDict(extra="allow")
    id: str
    dimension: str
    prompt: str
    scale_min: int = 1
    scale_max: int = 5
    reverse_scored: bool = False
    rubric_map: dict[str, float] | None = None


class AssessmentDefinition(BaseModel):
    assessment_id: str
    version: str
    locale: str
    scoring_version: str
    dimensions: list[str]
    items: list[AssessmentItem]
    answer_options: list[AnswerOption]


class RawResponse(BaseModel):
    item_id: str
    value: int | str


class AssessmentSubmission(BaseModel):
    user_id: str = "demo-user"
    locale: str = "vi-VN"
    responses: list[RawResponse]


class DimensionScore(BaseModel):
    dimension: str
    raw_score: float
    normalized_score: float
    answered_items: int
    max_items: int


class DeterministicAssessmentSnapshot(BaseModel):
    artifact_type: Literal["deterministic_assessment_snapshot"] = "deterministic_assessment_snapshot"
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    assessment_version: str
    item_bank_version: str
    scoring_version: str
    assessment_versions: dict[str, str]
    scoring_versions: dict[str, str]
    locale: str
    scores: list[DimensionScore]
    completeness: float
    top_signals: list[str]


class ModelScoringSnapshot(BaseModel):
    artifact_type: Literal["model_scoring_snapshot"] = "model_scoring_snapshot"
    model_name: str
    model_version: str
    lineage: str
    confidence_by_dimension: dict[str, float]
    rationale_anchors: list[str]
    locale: str


class ScoringDiff(BaseModel):
    artifact_type: Literal["scoring_diff"] = "scoring_diff"
    deltas: dict[str, float]
    aggregate_disagreement: float
    threshold_crossed: bool


class ScoringArbitrationVerdict(BaseModel):
    artifact_type: Literal["scoring_arbitration_verdict"] = "scoring_arbitration_verdict"
    mode: Literal["deterministic_only", "blend", "model_suppressed"]
    fallback_reason: str | None = None
    visible_model_output: bool = False


class OccupationIdentityEntry(BaseModel):
    onet_soc_code: str = Field(min_length=1)
    title: str = Field(min_length=1)
    description: str = Field(min_length=1)
    related_role_families: list[str] = Field(default_factory=list)


class OccupationCatalogFixture(BaseModel):
    identity_version: str = Field(min_length=1)
    occupations: list[OccupationIdentityEntry]


class OccupationInterestProfileEntry(BaseModel):
    model_config = ConfigDict(extra="allow")
    onet_soc_code: str = Field(min_length=1)
    interest_profile: dict[str, float]

    @field_validator("interest_profile")
    @classmethod
    def validate_interest_profile(cls, value: dict[str, float]) -> dict[str, float]:
        return _validate_profile_dimensions(value, RIASEC_DIMENSIONS, "interest_profile")


class OccupationInterestProfileFixture(BaseModel):
    interest_profile_version: str = Field(min_length=1)
    similarity_metric: str = Field(min_length=1)
    entries: list[OccupationInterestProfileEntry]


class OccupationWorkFitProfileEntry(BaseModel):
    onet_soc_code: str = Field(min_length=1)
    work_style_profile: dict[str, float]
    eq_profile: dict[str, float]

    @field_validator("work_style_profile")
    @classmethod
    def validate_work_style_profile(cls, value: dict[str, float]) -> dict[str, float]:
        return _validate_profile_dimensions(value, BIG_FIVE_DIMENSIONS, "work_style_profile")

    @field_validator("eq_profile")
    @classmethod
    def validate_eq_profile(cls, value: dict[str, float]) -> dict[str, float]:
        return _validate_profile_dimensions(value, EQ_DIMENSIONS, "eq_profile")


class OccupationWorkFitFixture(BaseModel):
    workfit_mapping_version: str = Field(min_length=1)
    derivation_artifact: str = Field(min_length=1)
    entries: list[OccupationWorkFitProfileEntry]


class OccupationMarketEvidenceEntry(BaseModel):
    onet_soc_code: str = Field(min_length=1)
    geography: str = Field(min_length=1)
    demand_signal: float
    salary_signal: float
    freshness_score: float
    provenance: str = Field(min_length=1)
    citations: list[str] = Field(default_factory=list)

    @field_validator("demand_signal", "salary_signal", "freshness_score")
    @classmethod
    def validate_score_signal(cls, value: float) -> float:
        if not 0 <= value <= 1:
            raise ValueError("market signals must be between 0 and 1")
        return value


class OccupationMarketEvidenceFixture(BaseModel):
    market_snapshot_version: str = Field(min_length=1)
    policy_version: str = Field(min_length=1)
    entries: list[OccupationMarketEvidenceEntry]


class MajorTaxonomyEntry(BaseModel):
    major_id: str
    cluster_name: str
    aliases: list[str]
    interest_profile: dict[str, float]
    work_style_profile: dict[str, float]
    eq_profile: dict[str, float]
    related_role_families: list[str]


class MajorFitCandidate(BaseModel):
    major_id: str
    cluster_name: str
    interest_fit: float
    work_style_fit: float
    market_fit: float
    overall_score: float
    supporting_role_families: list[str]
    rationale: list[str]


class MajorFitCandidateList(BaseModel):
    artifact_type: Literal["major_fit_candidate_list"] = "major_fit_candidate_list"
    candidates: list[MajorFitCandidate]


class MarketEvidenceEntry(BaseModel):
    major_id: str
    geography: str
    demand_signal: float
    salary_signal: float
    freshness_score: float
    citations: list[str]


class OccupationFitCandidate(BaseModel):
    onet_soc_code: str
    title: str
    description: str
    interest_fit: float
    work_fit: float
    market_fit: float
    overall_score: float
    scoring_formula_version: str
    interest_profile_version: str
    workfit_mapping_version: str
    market_snapshot_version: str
    supporting_role_families: list[str] = Field(default_factory=list)
    missing_data_flags: list[str] = Field(default_factory=list)
    rationale: list[str] = Field(default_factory=list)

    # RAG enhancement fields (optional)
    rag_narrative: str | None = None
    rag_market_context: dict | None = None
    rag_onet_skills: list[str] | None = None  # O*NET standardized skills (English)
    rag_market_skills: list[str] | None = None  # VietJobs technical skills
    rag_soft_skills: list[str] | None = None  # VietJobs soft skills
    rag_career_guidance: list[dict] | None = None
    rag_related_occupations: list[dict] | None = None  # Related occupations from VietJobs
    rag_enabled: bool = False


class OccupationFitCandidateList(BaseModel):
    artifact_type: Literal["occupation_fit_candidate_list"] = "occupation_fit_candidate_list"
    candidates: list[OccupationFitCandidate]


class MarketEvidenceSnapshot(BaseModel):
    artifact_type: Literal["market_evidence_snapshot"] = "market_evidence_snapshot"
    market_snapshot_version: str
    policy_version: str
    entries: list[OccupationMarketEvidenceEntry]


class RecommendationDraft(BaseModel):
    artifact_type: Literal["recommendation_draft"] = "recommendation_draft"
    user_id: str
    deterministic_snapshot: DeterministicAssessmentSnapshot
    occupation_fit_candidate_list: OccupationFitCandidateList
    market_evidence_snapshot: MarketEvidenceSnapshot
    narrative: str
    roadmap: list[str]
    assumptions: list[str]
    confidence_notes: list[str]


class QAVerdict(BaseModel):
    artifact_type: Literal["qa_verdict"] = "qa_verdict"
    passed: bool
    issues: list[str]


class ResourceSpec(BaseModel):
    provider: Literal["huggingface", "kaggle"]
    resource_type: Literal["dataset", "model"]
    id: str
    purpose: str
    enabled: bool = True
    metadata_only: bool = False
