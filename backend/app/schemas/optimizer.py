"""Pydantic payload models for the optimizer endpoints (T2.1).

Findings carry either recurring monthly savings (underutilized resources) or one-time
excess spend (cost spikes); the two categories are never merged into one figure.
"""

from typing import Any, Literal

from pydantic import BaseModel, Field

FindingType = Literal["underutilized", "spike"]
SavingsType = Literal["monthly", "one_time"]


class Finding(BaseModel):
    """A single detected inefficiency."""

    finding_id: str
    finding_type: FindingType
    resource_id: str | None
    resource_name: str | None = None
    service: str | None
    resource_type: str | None = None
    region: str | None = None
    savings_type: SavingsType
    estimated_savings_usd: float = Field(ge=0)
    detected_at: str | None = None
    evidence: dict[str, Any]


class FindingsData(BaseModel):
    """Payload for GET /api/v1/optimizer/findings."""

    finding_count: int = Field(ge=0)
    total_monthly_savings_usd: float = Field(ge=0)
    total_one_time_savings_usd: float = Field(ge=0)
    findings: list[Finding]


class Recommendation(BaseModel):
    """An actionable suggestion derived from a finding."""

    recommendation_id: str
    title: str
    description: str
    finding_id: str
    finding_type: FindingType
    resource_id: str | None
    service: str | None
    savings_type: SavingsType
    estimated_savings_usd: float = Field(ge=0)
    evidence: dict[str, Any]
    action_steps: list[str]
    calculation_basis: str


class RecommendationsData(BaseModel):
    """Payload for GET /api/v1/optimizer/recommendations."""

    recommendation_count: int = Field(ge=0)
    total_monthly_savings_usd: float = Field(ge=0)
    total_one_time_savings_usd: float = Field(ge=0)
    recommendations: list[Recommendation]


__all__ = [
    "Finding",
    "FindingsData",
    "Recommendation",
    "RecommendationsData",
]
