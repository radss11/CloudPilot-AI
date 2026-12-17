"""
Infrastructure Cost Estimator service (T3.1).

Plain functions only. All rates come from the pricing catalogs via
`data/loader.py::load_pricing`; nothing is hardcoded here. Calculations use
`decimal.Decimal` (catalog floats converted through `str` for exactness) and money is
rounded to cents only at presentation — annual figures are computed from the unrounded
monthly amounts.

Error convention: unknown catalog configurations raise `ValueError` whose message lists
the supported values. API routes translate that into a 422 envelope response with the
code `UNSUPPORTED_CONFIGURATION`.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from data.loader import load_pricing
from app.schemas.estimator import (
    DISCLAIMER,
    Ec2Input,
    LambdaInput,
    RdsInput,
    S3Input,
)

CURRENCY = "USD"
REGION = "ap-south-1"
_CENT = Decimal("0.01")
_HUNDRED = Decimal("100")


# ── Decimal helpers ─────────────────────────────────────────────────────────────

def _dec(value: Any) -> Decimal:
    """Convert a numeric value to Decimal via its string form for exactness."""
    return Decimal(str(value))


def _money(value: Decimal) -> float:
    """Round a Decimal amount to cents for presentation."""
    return float(value.quantize(_CENT, rounding=ROUND_HALF_UP))


def _rate(value: Any) -> str:
    """Format a catalog rate without scientific notation or trailing noise."""
    return format(_dec(value).normalize(), "f")


def _pricing_source(catalog: dict[str, Any]) -> str:
    return f"{catalog['catalog_id']} v{catalog['version']} — illustrative demo values"


# ── Result assembly ────────────────────────────────────────────────────────────

def _breakdown(item: str, monthly: Decimal, detail: str) -> dict[str, Any]:
    return {
        "item": item,
        "monthly_usd": _money(monthly),
        "annual_usd": _money(monthly * 12),
        "detail": detail,
    }


def _result(
    *,
    kind: str,
    name: str,
    label: str,
    recurring: Decimal,
    one_time: Decimal,
    breakdown: list[dict[str, Any]],
    assumptions: list[str],
    pricing_sources: list[str],
) -> dict[str, Any]:
    return {
        "kind": kind,
        "name": name,
        "label": label,
        "monthly_recurring_usd": _money(recurring),
        "annual_recurring_usd": _money(recurring * 12),
        "one_time_usd": _money(one_time),
        "first_year_total_usd": _money(recurring * 12 + one_time),
        "cost_breakdown": breakdown,
        "assumptions": assumptions,
        "currency": CURRENCY,
        "region": REGION,
        "pricing_sources": pricing_sources,
        "disclaimer": DISCLAIMER,
    }


def _extras(input_model: Any) -> tuple[Decimal, Decimal, list[dict[str, Any]], list[str]]:
    """Supporting-cost fields shared by every estimate input."""
    extra_monthly = _dec(input_model.extra_monthly_usd)
    extra_one_time = _dec(input_model.extra_one_time_usd)
    breakdown: list[dict[str, Any]] = []
    assumptions: list[str] = []
    if extra_monthly > 0:
        breakdown.append(
            _breakdown(
                "Additional recurring cost",
                extra_monthly,
                "Explicit supporting cost supplied by the requester; not part of the "
                "primary infrastructure estimate.",
            )
        )
    if extra_one_time > 0:
        assumptions.append(
            "A one-time supporting cost was supplied and is reported separately from "
            "recurring monthly costs."
        )
    return extra_monthly, extra_one_time, breakdown, assumptions


# ── EC2 ────────────────────────────────────────────────────────────────────────

def estimate_ec2(input_model: Ec2Input) -> tuple[dict[str, Any], Decimal, Decimal]:
    catalog = load_pricing("ec2_pricing.json")
    rates = {c["instance_type"]: _dec(c["hourly_rate_usd"]) for c in catalog["configurations"]}
    if input_model.instance_type not in rates:
        raise ValueError(
            f"Unsupported EC2 instance type '{input_model.instance_type}'. "
            f"Supported types: {', '.join(sorted(rates))}."
        )

    hourly = rates[input_model.instance_type]
    hours = _dec(input_model.monthly_running_hours)
    count = Decimal(input_model.instance_count)
    storage_rate = _dec(catalog["storage_gp3_per_gb_month"])
    transfer_rate = _dec(catalog["data_transfer_out_per_gb"])

    compute = hours * count * hourly
    storage = _dec(input_model.storage_gb) * storage_rate
    transfer = _dec(input_model.data_transfer_out_gb) * transfer_rate
    extra_monthly, extra_one_time, breakdown, assumptions = _extras(input_model)
    recurring = compute + storage + transfer + extra_monthly

    breakdown = [
        _breakdown(
            "Compute",
            compute,
            f"{_rate(hourly)} USD/hour × {input_model.instance_count} instance(s) × "
            f"{input_model.monthly_running_hours} running hours/month",
        ),
        _breakdown(
            "Storage (EBS gp3)",
            storage,
            f"{input_model.storage_gb} GB total provisioned × "
            f"{_rate(storage_rate)} USD/GB-month",
        ),
        _breakdown(
            "Data transfer out",
            transfer,
            f"{input_model.data_transfer_out_gb} GB × "
            f"{_rate(transfer_rate)} USD/GB",
        ),
        *breakdown,
    ]
    assumptions = [
        "On-demand pricing; illustrative demo values for ap-south-1.",
        "monthly_running_hours is per instance; the instance count multiplies compute only.",
        "storage_gb is the total provisioned gp3 volume across all instances.",
        "Data transfer is charged at the catalog egress rate for the supplied volume.",
        *assumptions,
    ]

    label = f"EC2 {input_model.instance_type} × {input_model.instance_count}"
    name = input_model.name or label
    result = _result(
        kind="ec2",
        name=name,
        label=label,
        recurring=recurring,
        one_time=extra_one_time,
        breakdown=breakdown,
        assumptions=assumptions,
        pricing_sources=[_pricing_source(catalog)],
    )
    return result, recurring, extra_one_time


# ── Lambda ─────────────────────────────────────────────────────────────────────

def estimate_lambda(input_model: LambdaInput) -> tuple[dict[str, Any], Decimal, Decimal]:
    catalog = load_pricing("lambda_pricing.json")
    memory_options = {int(c["memory_mb"]): _dec(c["memory_gb"]) for c in catalog["configurations"]}
    if input_model.memory_mb not in memory_options:
        raise ValueError(
            f"Unsupported Lambda memory configuration '{input_model.memory_mb} MB'. "
            f"Supported options: {', '.join(f'{mb} MB' for mb in sorted(memory_options))}."
        )

    memory_gb = memory_options[input_model.memory_mb]
    compute_rate = _dec(catalog["compute_per_gb_second_usd"])
    request_rate = _dec(catalog["requests_per_million_usd"])
    invocations = Decimal(input_model.monthly_invocations)
    duration_seconds = _dec(input_model.average_duration_ms) / Decimal("1000")

    gb_seconds = invocations * duration_seconds * memory_gb
    compute = gb_seconds * compute_rate
    requests_cost = invocations / Decimal("1_000_000") * request_rate
    extra_monthly, extra_one_time, breakdown, assumptions = _extras(input_model)
    recurring = compute + requests_cost + extra_monthly

    breakdown = [
        _breakdown(
            "Compute",
            compute,
            f"{input_model.monthly_invocations:,} invocations × "
            f"{input_model.average_duration_ms} ms average duration (= "
            f"{_rate(duration_seconds)} s) × {_rate(memory_gb)} GB = "
            f"{_rate(gb_seconds)} GB-seconds × {_rate(compute_rate)} USD/GB-second",
        ),
        _breakdown(
            "Requests",
            requests_cost,
            f"{input_model.monthly_invocations:,} invocations ÷ 1,000,000 × "
            f"{_rate(request_rate)} USD per million requests",
        ),
        *breakdown,
    ]
    assumptions = [
        "Average duration is constant across invocations; milliseconds are converted "
        "to seconds exactly once before computing GB-seconds.",
        "The free tier is not applied; the estimate assumes a production account with "
        "existing usage.",
        "Memory size is matched against the catalog configuration list.",
        *assumptions,
    ]

    label = f"Lambda {input_model.memory_mb} MB, {input_model.monthly_invocations:,} invocations/month"
    name = input_model.name or label
    result = _result(
        kind="lambda",
        name=name,
        label=label,
        recurring=recurring,
        one_time=extra_one_time,
        breakdown=breakdown,
        assumptions=assumptions,
        pricing_sources=[_pricing_source(catalog)],
    )
    return result, recurring, extra_one_time


# ── S3 ──────────────────────────────────────────────────────────────────────────

def estimate_s3(input_model: S3Input) -> tuple[dict[str, Any], Decimal, Decimal]:
    catalog = load_pricing("s3_pricing.json")
    classes = {c["class_id"]: c for c in catalog["storage_classes"]}
    selected = classes.get(input_model.storage_class)
    if selected is None:
        raise ValueError(
            f"Unsupported S3 storage class '{input_model.storage_class}'. "
            f"Supported class ids: {', '.join(sorted(classes))}."
        )

    storage_rate = _dec(selected["storage_per_gb_month_usd"])
    storage = _dec(input_model.storage_gb) * storage_rate
    extra_monthly, extra_one_time, breakdown, assumptions = _extras(input_model)
    recurring = storage + extra_monthly

    breakdown = [
        _breakdown(
            "Storage",
            storage,
            f"{selected['storage_class']} — {input_model.storage_gb} GB × "
            f"{_rate(storage_rate)} USD/GB-month",
        ),
        *breakdown,
    ]
    assumptions = [
        "Storage cost only: request charges, retrieval fees, Intelligent-Tiering "
        "monitoring fees, and minimum-storage-duration surcharges are excluded from "
        "this estimate.",
        "The stored volume is assumed constant throughout the month.",
        *assumptions,
    ]

    label = f"S3 {selected['storage_class']} ({input_model.storage_gb} GB)"
    name = input_model.name or label
    result = _result(
        kind="s3",
        name=name,
        label=label,
        recurring=recurring,
        one_time=extra_one_time,
        breakdown=breakdown,
        assumptions=assumptions,
        pricing_sources=[_pricing_source(catalog)],
    )
    return result, recurring, extra_one_time


# ── RDS ─────────────────────────────────────────────────────────────────────────

def estimate_rds(input_model: RdsInput) -> tuple[dict[str, Any], Decimal, Decimal]:
    catalog = load_pricing("rds_pricing.json")
    rates = {c["instance_class"]: _dec(c["hourly_rate_usd"]) for c in catalog["configurations"]}
    if input_model.instance_class not in rates:
        raise ValueError(
            f"Unsupported RDS instance class '{input_model.instance_class}'. "
            f"Supported classes: {', '.join(sorted(rates))}."
        )

    hourly = rates[input_model.instance_class]
    hours = _dec(input_model.monthly_running_hours)
    count = Decimal(input_model.instance_count)
    storage_rate = _dec(catalog["storage_gp2_per_gb_month"])

    compute = hours * count * hourly
    storage = _dec(input_model.storage_gb) * storage_rate
    extra_monthly, extra_one_time, breakdown, assumptions = _extras(input_model)
    recurring = compute + storage + extra_monthly

    breakdown = [
        _breakdown(
            "Compute",
            compute,
            f"{_rate(hourly)} USD/hour × {input_model.instance_count} instance(s) × "
            f"{input_model.monthly_running_hours} running hours/month",
        ),
        _breakdown(
            "Storage (gp2)",
            storage,
            f"{input_model.storage_gb} GB total allocated × "
            f"{_rate(storage_rate)} USD/GB-month",
        ),
        *breakdown,
    ]
    assumptions = [
        "Single-AZ MySQL 8.0 on-demand pricing; illustrative demo values for ap-south-1.",
        "Multi-AZ deployment, I/O charges, backup storage beyond the allocated volume, "
        "and data transfer are excluded from this estimate.",
        "monthly_running_hours is per instance; storage_gb is the total allocated volume.",
        *assumptions,
    ]

    label = f"RDS {input_model.instance_class} × {input_model.instance_count}"
    name = input_model.name or label
    result = _result(
        kind="rds",
        name=name,
        label=label,
        recurring=recurring,
        one_time=extra_one_time,
        breakdown=breakdown,
        assumptions=assumptions,
        pricing_sources=[_pricing_source(catalog)],
    )
    return result, recurring, extra_one_time


# ── Dispatch and comparison ─────────────────────────────────────────────────────

def _estimate(input_model: Any) -> tuple[dict[str, Any], Decimal, Decimal]:
    dispatch = {
        "ec2": estimate_ec2,
        "lambda": estimate_lambda,
        "s3": estimate_s3,
        "rds": estimate_rds,
    }
    handler = dispatch[input_model.kind]
    return handler(input_model)


def estimate_any(input_model: Any) -> dict[str, Any]:
    """Public single-estimate entry point used by the estimate route."""
    return _estimate(input_model)[0]


def compare_alternatives(
    alternatives: list[Any],
    migration_one_time_usd: float,
) -> dict[str, Any]:
    """Compare exactly two alternatives: first is the baseline, second the target.

    Savings are computed as baseline minus target, so a target that costs more yields a
    negative savings figure. Break-even is returned only when the target reduces the
    recurring monthly cost; otherwise it is null with an explanatory status.
    """
    baseline_result, baseline_recurring, baseline_one_time = _estimate(alternatives[0])
    target_result, target_recurring, target_one_time = _estimate(alternatives[1])

    migration = _dec(migration_one_time_usd)
    difference = target_recurring - baseline_recurring
    savings = baseline_recurring - target_recurring

    if baseline_recurring > 0:
        percent_difference = float(
            (difference / baseline_recurring * _HUNDRED).quantize(_CENT, rounding=ROUND_HALF_UP)
        )
    else:
        percent_difference = None

    lower_cost = (
        baseline_result["name"] if baseline_recurring <= target_recurring else target_result["name"]
    )

    achieves_savings = savings > 0
    if achieves_savings and migration > 0:
        break_even_months = _money(migration / savings)
        status = "achieves_savings"
        note = (
            f"Break-even = migration cost ({_money(migration)} USD) ÷ monthly savings "
            f"({_money(savings)} USD)."
        )
    elif achieves_savings:
        break_even_months = 0.0
        status = "achieves_savings"
        note = "No migration cost was supplied; recurring savings begin immediately."
    elif savings == 0:
        break_even_months = None
        status = "no_recurring_savings"
        note = "The alternatives have identical recurring monthly costs; break-even is not applicable."
    else:
        break_even_months = None
        status = "no_recurring_savings"
        note = (
            "The target alternative increases the recurring monthly cost; break-even "
            "is not applicable."
        )

    pricing_sources = sorted(
        set(baseline_result["pricing_sources"]) | set(target_result["pricing_sources"])
    )
    assumptions = list(dict.fromkeys(
        [*baseline_result["assumptions"], *target_result["assumptions"]]
    ))

    return {
        "baseline_name": baseline_result["name"],
        "target_name": target_result["name"],
        "alternatives": [
            {
                "name": baseline_result["name"],
                "kind": baseline_result["kind"],
                "monthly_recurring_usd": baseline_result["monthly_recurring_usd"],
                "annual_recurring_usd": baseline_result["annual_recurring_usd"],
                "one_time_usd": baseline_result["one_time_usd"],
                "first_year_total_usd": baseline_result["first_year_total_usd"],
            },
            {
                "name": target_result["name"],
                "kind": target_result["kind"],
                "monthly_recurring_usd": target_result["monthly_recurring_usd"],
                "annual_recurring_usd": target_result["annual_recurring_usd"],
                "one_time_usd": target_result["one_time_usd"],
                "first_year_total_usd": target_result["first_year_total_usd"],
            },
        ],
        "monthly_difference_usd": _money(difference),
        "percent_difference": percent_difference,
        "lower_cost_alternative": lower_cost,
        "monthly_savings_usd": _money(savings),
        "annual_savings_usd": _money(savings * 12),
        "migration_one_time_usd": _money(migration),
        "target_first_year_with_migration_usd": _money(
            target_recurring * 12 + target_one_time + migration
        ),
        "break_even_months": break_even_months,
        "break_even_status": status,
        "break_even_note": note,
        "currency": CURRENCY,
        "region": REGION,
        "pricing_sources": pricing_sources,
        "disclaimer": DISCLAIMER,
    }


# ── Architecture catalogue ──────────────────────────────────────────────────────

def get_architecture_options() -> dict[str, Any]:
    """Supported estimator inputs and rates, sourced from the pricing catalogs."""
    ec2 = load_pricing("ec2_pricing.json")
    lam = load_pricing("lambda_pricing.json")
    s3 = load_pricing("s3_pricing.json")
    rds = load_pricing("rds_pricing.json")

    return {
        "currency": CURRENCY,
        "region": REGION,
        "options": {
            "ec2": {
                "instance_types": [c["instance_type"] for c in ec2["configurations"]],
                "storage_per_gb_month_usd": ec2["storage_gp3_per_gb_month"],
                "data_transfer_out_per_gb_usd": ec2["data_transfer_out_per_gb"],
                "input_fields": [
                    "instance_type",
                    "monthly_running_hours",
                    "instance_count",
                    "storage_gb",
                    "data_transfer_out_gb",
                    "extra_monthly_usd",
                    "extra_one_time_usd",
                ],
            },
            "lambda": {
                "memory_options": [
                    {"memory_mb": int(c["memory_mb"]), "memory_gb": float(c["memory_gb"])}
                    for c in lam["configurations"]
                ],
                "compute_per_gb_second_usd": lam["compute_per_gb_second_usd"],
                "requests_per_million_usd": lam["requests_per_million_usd"],
                "input_fields": [
                    "monthly_invocations",
                    "memory_mb",
                    "average_duration_ms",
                    "extra_monthly_usd",
                    "extra_one_time_usd",
                ],
            },
            "s3": {
                "storage_classes": [
                    {
                        "class_id": c["class_id"],
                        "storage_class": c["storage_class"],
                        "storage_per_gb_month_usd": c["storage_per_gb_month_usd"],
                    }
                    for c in s3["storage_classes"]
                ],
                "input_fields": [
                    "storage_class",
                    "storage_gb",
                    "extra_monthly_usd",
                    "extra_one_time_usd",
                ],
            },
            "rds": {
                "instance_classes": [c["instance_class"] for c in rds["configurations"]],
                "storage_per_gb_month_usd": rds["storage_gp2_per_gb_month"],
                "input_fields": [
                    "instance_class",
                    "monthly_running_hours",
                    "instance_count",
                    "storage_gb",
                    "extra_monthly_usd",
                    "extra_one_time_usd",
                ],
            },
        },
        "pricing_sources": [
            _pricing_source(ec2),
            _pricing_source(lam),
            _pricing_source(s3),
            _pricing_source(rds),
        ],
        "disclaimer": DISCLAIMER,
    }
