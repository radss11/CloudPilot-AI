"""Pydantic models for the Infrastructure Cost Estimator (T3.1).

Inputs form a `kind`-discriminated union so one endpoint can accept EC2, Lambda, S3,
and RDS estimates, and a comparison can mix alternatives of different kinds. Every
alternative also carries explicit supporting-cost fields so recurring and one-time
amounts stay separate.
"""

from typing import Annotated, Literal, Union

from pydantic import BaseModel, Field

Kind = Literal["ec2", "lambda", "s3", "rds"]

DISCLAIMER = (
    "Prices are illustrative demo values for portfolio use only; "
    "not official AWS prices."
)


# ── Estimate inputs ─────────────────────────────────────────────────────────────

class EstimateInputBase(BaseModel):
    """Fields shared by every estimate input (and comparison alternative)."""

    name: str | None = Field(default=None, description="Optional label for comparisons.")
    extra_monthly_usd: float = Field(
        default=0.0,
        ge=0,
        description="Additional recurring monthly cost not covered by the primary estimate.",
    )
    extra_one_time_usd: float = Field(
        default=0.0,
        ge=0,
        description="Additional one-time cost not covered by the primary estimate.",
    )


class Ec2Input(EstimateInputBase):
    kind: Literal["ec2"]
    instance_type: str
    monthly_running_hours: float = Field(gt=0, le=744)
    instance_count: int = Field(default=1, ge=1, le=100)
    storage_gb: float = Field(ge=0)
    data_transfer_out_gb: float = Field(default=0.0, ge=0)


class LambdaInput(EstimateInputBase):
    kind: Literal["lambda"]
    monthly_invocations: int = Field(gt=0, le=10_000_000_000)
    memory_mb: int = Field(gt=0)
    average_duration_ms: float = Field(gt=0, le=900_000)


class S3Input(EstimateInputBase):
    kind: Literal["s3"]
    storage_class: str
    storage_gb: float = Field(ge=0)


class RdsInput(EstimateInputBase):
    kind: Literal["rds"]
    instance_class: str
    monthly_running_hours: float = Field(gt=0, le=744)
    instance_count: int = Field(default=1, ge=1, le=100)
    storage_gb: float = Field(ge=0)


AnyEstimateInput = Annotated[
    Union[Ec2Input, LambdaInput, S3Input, RdsInput],
    Field(discriminator="kind"),
]


class CompareRequest(BaseModel):
    """Compare exactly two alternatives; the first is the baseline, the second the target."""

    alternatives: list[AnyEstimateInput] = Field(min_length=2, max_length=2)
    migration_one_time_usd: float = Field(default=0.0, ge=0)


# ── Response payloads ───────────────────────────────────────────────────────────

class CostBreakdownItem(BaseModel):
    item: str
    monthly_usd: float
    annual_usd: float
    detail: str


class EstimateData(BaseModel):
    kind: Kind
    name: str
    label: str
    monthly_recurring_usd: float
    annual_recurring_usd: float
    one_time_usd: float
    first_year_total_usd: float
    cost_breakdown: list[CostBreakdownItem]
    assumptions: list[str]
    currency: str
    region: str
    pricing_sources: list[str]
    disclaimer: str


class ComparisonAlternative(BaseModel):
    name: str
    kind: Kind
    monthly_recurring_usd: float
    annual_recurring_usd: float
    one_time_usd: float
    first_year_total_usd: float


class ComparisonData(BaseModel):
    baseline_name: str
    target_name: str
    alternatives: list[ComparisonAlternative]
    monthly_difference_usd: float
    percent_difference: float | None
    lower_cost_alternative: str
    monthly_savings_usd: float
    annual_savings_usd: float
    migration_one_time_usd: float
    target_first_year_with_migration_usd: float
    break_even_months: float | None
    break_even_status: Literal["achieves_savings", "no_recurring_savings"]
    break_even_note: str
    currency: str
    region: str
    pricing_sources: list[str]
    disclaimer: str


class S3StorageClassInfo(BaseModel):
    class_id: str
    storage_class: str
    storage_per_gb_month_usd: float


class Ec2Option(BaseModel):
    instance_types: list[str]
    storage_per_gb_month_usd: float
    data_transfer_out_per_gb_usd: float
    input_fields: list[str]


class LambdaMemoryOption(BaseModel):
    memory_mb: int
    memory_gb: float


class LambdaOption(BaseModel):
    memory_options: list[LambdaMemoryOption]
    compute_per_gb_second_usd: float
    requests_per_million_usd: float
    input_fields: list[str]


class S3Option(BaseModel):
    storage_classes: list[S3StorageClassInfo]
    input_fields: list[str]


class RdsOption(BaseModel):
    instance_classes: list[str]
    storage_per_gb_month_usd: float
    input_fields: list[str]


class ArchitecturesData(BaseModel):
    currency: str
    region: str
    options: dict[str, Ec2Option | LambdaOption | S3Option | RdsOption]
    pricing_sources: list[str]
    disclaimer: str


__all__ = [
    "AnyEstimateInput",
    "ArchitecturesData",
    "ComparisonAlternative",
    "ComparisonData",
    "CompareRequest",
    "CostBreakdownItem",
    "DISCLAIMER",
    "Ec2Input",
    "Ec2Option",
    "EstimateData",
    "LambdaInput",
    "LambdaMemoryOption",
    "LambdaOption",
    "RdsInput",
    "RdsOption",
    "S3Input",
    "S3Option",
    "S3StorageClassInfo",
]
