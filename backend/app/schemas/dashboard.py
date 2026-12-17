"""Pydantic payload models for the dashboard endpoints (T2.1).

Route handlers validate the service-layer payload against these models before
wrapping it in the standard response envelope, so the OpenAPI docs and the
actual response shapes stay in sync.
"""

from pydantic import BaseModel, Field


class MonthTotal(BaseModel):
    """Spend for a single month."""

    month: str = Field(examples=["2024-08"])
    total_spend_usd: float = Field(ge=0)


class DailyTotal(BaseModel):
    """Total spend across all services for a single day."""

    date: str = Field(examples=["2024-08-19"])
    amount_usd: float = Field(ge=0)


class CurrentMonthSummary(BaseModel):
    """Latest month present in the billing data, with month-over-month change."""

    month: str
    total_spend_usd: float = Field(ge=0)
    change_usd: float | None
    change_percent: float | None


class FindingsSummary(BaseModel):
    """Finding counts and savings totals, reported per savings category."""

    underutilized_count: int = Field(ge=0)
    spike_count: int = Field(ge=0)
    total_monthly_savings_usd: float = Field(ge=0)
    total_one_time_savings_usd: float = Field(ge=0)


class DashboardSummaryData(BaseModel):
    """Payload for GET /api/v1/dashboard/summary."""

    current_month: CurrentMonthSummary
    previous_month: MonthTotal
    comparison_day_window: int = Field(ge=0)
    comparison_basis: str
    findings_summary: FindingsSummary


class SpendingHistoryData(BaseModel):
    """Payload for GET /api/v1/dashboard/spending-history."""

    months_returned: int = Field(ge=0)
    months: list[MonthTotal]
    daily_totals: list[DailyTotal]


class ServiceSpend(BaseModel):
    """One service's spend within the requested month."""

    service: str
    spend_usd: float = Field(ge=0)
    percent_of_total: float = Field(ge=0)
    change_vs_previous_month_percent: float | None


class ServiceBreakdownData(BaseModel):
    """Payload for GET /api/v1/dashboard/service-breakdown."""

    month: str
    day_window: int = Field(ge=0)
    total_spend_usd: float = Field(ge=0)
    services: list[ServiceSpend]


# Shared re-export so routes can import everything from one place.
__all__ = [
    "CurrentMonthSummary",
    "DailyTotal",
    "DashboardSummaryData",
    "FindingsSummary",
    "MonthTotal",
    "ServiceBreakdownData",
    "ServiceSpend",
    "SpendingHistoryData",
]
