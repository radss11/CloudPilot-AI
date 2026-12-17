"""Optimizer routes (T2.1): findings and recommendations."""

import logging

from fastapi import APIRouter, Query

from app.config.settings import get_settings
from app.schemas.common import success_response
from app.schemas.optimizer import FindingsData, RecommendationsData
from app.services import cost_service

logger = logging.getLogger(__name__)

router = APIRouter()

_FINDING_TYPE_PATTERN = r"^(all|underutilized|spike)$"


def _totals(findings: list[dict]) -> dict[str, float]:
    """Monthly and one-time savings totals, kept as separate figures."""
    monthly = sum(
        f["estimated_savings_usd"] for f in findings if f["savings_type"] == "monthly"
    )
    one_time = sum(
        f["estimated_savings_usd"] for f in findings if f["savings_type"] == "one_time"
    )
    return {"monthly": round(monthly, 2), "one_time": round(one_time, 2)}


@router.get("/findings", summary="Optimization findings", tags=["Optimizer"])
def get_findings(
    finding_type: str = Query(
        default="all",
        pattern=_FINDING_TYPE_PATTERN,
        description="Filter: all, underutilized, or spike.",
    ),
    min_savings_usd: float = Query(
        default=0.0,
        ge=0,
        description="Only return findings with estimated savings at or above this value.",
    ),
) -> dict:
    """Detected inefficiencies: underutilized resources and cost spikes."""
    settings = get_settings()
    findings = cost_service.get_all_findings()
    if finding_type != "all":
        findings = [f for f in findings if f["finding_type"] == finding_type]
    findings = [f for f in findings if f["estimated_savings_usd"] >= min_savings_usd]

    totals = _totals(findings)
    payload = {
        "finding_count": len(findings),
        "total_monthly_savings_usd": totals["monthly"],
        "total_one_time_savings_usd": totals["one_time"],
        "findings": findings,
    }
    data = FindingsData.model_validate(payload).model_dump()
    return success_response(data, data_source=settings.data_source)


@router.get("/recommendations", summary="Optimization recommendations", tags=["Optimizer"])
def get_recommendations(
    limit: int = Query(default=20, ge=1, le=50, description="Maximum items to return."),
) -> dict:
    """Actionable recommendations derived from findings, sorted by estimated savings."""
    settings = get_settings()
    recommendations = cost_service.build_recommendations(cost_service.get_all_findings())
    recommendations = recommendations[:limit]

    totals = _totals(recommendations)
    payload = {
        "recommendation_count": len(recommendations),
        "total_monthly_savings_usd": totals["monthly"],
        "total_one_time_savings_usd": totals["one_time"],
        "recommendations": recommendations,
    }
    data = RecommendationsData.model_validate(payload).model_dump()
    return success_response(data, data_source=settings.data_source)
