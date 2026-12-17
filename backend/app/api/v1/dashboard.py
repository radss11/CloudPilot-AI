"""Dashboard routes (T2.1): summary, spending history, service breakdown."""

import logging

from fastapi import APIRouter, Query

from app.config.settings import get_settings
from app.schemas.common import success_response
from app.schemas.dashboard import (
    DashboardSummaryData,
    ServiceBreakdownData,
    SpendingHistoryData,
)
from app.services import cost_service

logger = logging.getLogger(__name__)

router = APIRouter()

_MONTH_PATTERN = r"^\d{4}-(0[1-9]|1[0-2])$"


@router.get("/summary", summary="Dashboard summary", tags=["Dashboard"])
def get_summary() -> dict:
    """Top-level spend metrics, month-over-month change, and findings summary."""
    settings = get_settings()
    data = DashboardSummaryData.model_validate(cost_service.get_summary()).model_dump()
    return success_response(data, data_source=settings.data_source)


@router.get("/spending-history", summary="Spending history", tags=["Dashboard"])
def get_spending_history(
    months: int = Query(default=3, ge=1, le=24, description="Number of months to return."),
) -> dict:
    """Monthly totals for the requested window plus the full daily totals series."""
    settings = get_settings()
    monthly = cost_service.get_monthly_totals()[-months:]
    payload = {
        "months_returned": len(monthly),
        "months": monthly,
        "daily_totals": cost_service.get_daily_totals(),
    }
    data = SpendingHistoryData.model_validate(payload).model_dump()
    return success_response(data, data_source=settings.data_source)


@router.get("/service-breakdown", summary="Service-wise spend", tags=["Dashboard"])
def get_service_breakdown(
    month: str | None = Query(
        default=None,
        pattern=_MONTH_PATTERN,
        description="Month as YYYY-MM. Defaults to the latest month in the data.",
    ),
) -> dict:
    """Spend per service for a month, with change vs the previous month's same window."""
    settings = get_settings()
    breakdown = cost_service.get_service_breakdown(month=month)
    data = ServiceBreakdownData.model_validate(breakdown).model_dump()
    return success_response(data, data_source=settings.data_source)
