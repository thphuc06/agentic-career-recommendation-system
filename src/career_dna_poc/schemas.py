from __future__ import annotations

from datetime import UTC, datetime
from typing import Literal

from pydantic import BaseModel, Field


class AnswerOption(BaseModel):
    value: int
    label: str


class AssessmentItem(BaseModel):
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


class MarketEvidenceSnapshot(BaseModel):
    artifact_type: Literal["market_evidence_snapshot"] = "market_evidence_snapshot"
    entries: list[MarketEvidenceEntry]


class RecommendationDraft(BaseModel):
    artifact_type: Literal["recommendation_draft"] = "recommendation_draft"
    user_id: str
    deterministic_snapshot: DeterministicAssessmentSnapshot
    major_fit_candidate_list: MajorFitCandidateList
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
