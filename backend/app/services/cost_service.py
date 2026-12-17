"""
Cost analysis service for the Cloud Cost Optimizer (T2.1).

Plain functions only — no classes, no repositories. All data comes from the loader in
`data/loader.py`; all thresholds come from `app/config/thresholds.py`.

Findings produced here are of two types only:
  - "underutilized": average CPU below UNDERUTIL_CPU_THRESHOLD. Savings are recurring
    ("monthly") and estimated as monthly_cost * DOWNSIZE_SAVINGS_FACTOR.
  - "spike": daily service spend above rolling mean + SPIKE_STDDEV_MULTIPLIER * std.
    Savings are "one_time" — the summed excess above the baseline across flagged days.

The two savings categories are always reported separately.
"""

from __future__ import annotations

import statistics
from datetime import date
from typing import Any

from app.config import thresholds
from data.loader import load_billing, load_resources, load_utilization

BillingRecord = dict[str, Any]
ResourceRecord = dict[str, Any]
UtilRecord = dict[str, Any]


# ── Small date helpers ──────────────────────────────────────────────────────────

def _month_of(date_str: str) -> str:
    """Return the YYYY-MM prefix of an ISO date string."""
    return date_str[:7]


def _day_of(date_str: str) -> int:
    """Return the day-of-month number of an ISO date string."""
    return int(date_str[8:10])


def _shift_month(month: str, delta: int) -> str:
    """Return the month shifted by `delta` months (delta may be negative)."""
    year, mon = int(month[:4]), int(month[5:7])
    total = year * 12 + (mon - 1) + delta
    return f"{total // 12:04d}-{total % 12 + 1:02d}"


def _parse_date(date_str: str) -> date:
    """Parse an ISO date string into a datetime.date."""
    return date.fromisoformat(date_str)


# ── Aggregation ─────────────────────────────────────────────────────────────────

def get_monthly_totals(billing: list[BillingRecord] | None = None) -> list[dict[str, Any]]:
    """Total spend per month, chronologically ordered."""
    billing = billing if billing is not None else load_billing()
    totals: dict[str, float] = {}
    for record in billing:
        totals[_month_of(record["date"])] = totals.get(_month_of(record["date"]), 0.0) + record["amount_usd"]
    return [
        {"month": month, "total_spend_usd": round(total, 2)}
        for month, total in sorted(totals.items())
    ]


def get_daily_totals(billing: list[BillingRecord] | None = None) -> list[dict[str, Any]]:
    """Total spend per day across all services, chronologically ordered."""
    billing = billing if billing is not None else load_billing()
    totals: dict[str, float] = {}
    for record in billing:
        totals[record["date"]] = totals.get(record["date"], 0.0) + record["amount_usd"]
    return [
        {"date": day, "amount_usd": round(total, 4)}
        for day, total in sorted(totals.items())
    ]


def get_latest_month(billing: list[BillingRecord] | None = None) -> str:
    """Return the latest YYYY-MM present in the billing data."""
    billing = billing if billing is not None else load_billing()
    return max(_month_of(record["date"]) for record in billing)


def month_window_comparison(
    billing: list[BillingRecord] | None = None,
    month: str | None = None,
) -> dict[str, Any]:
    """Compare a month against the previous month over the same day-of-month window.

    For an incomplete latest month (e.g. September 1–28), the previous month is summed
    over the same days (August 1–28) so the change is not distorted by month length.
    """
    billing = billing if billing is not None else load_billing()
    month = month or get_latest_month(billing)

    current_records = [r for r in billing if _month_of(r["date"]) == month]
    if not current_records:
        return {
            "month": month,
            "day_window": 0,
            "current_total_usd": 0.0,
            "previous_month": _shift_month(month, -1),
            "previous_window_total_usd": 0.0,
            "change_usd": None,
            "change_percent": None,
        }

    day_window = max(_day_of(r["date"]) for r in current_records)
    current_total = sum(r["amount_usd"] for r in current_records)

    previous_month = _shift_month(month, -1)
    previous_records = [
        r for r in billing
        if _month_of(r["date"]) == previous_month and _day_of(r["date"]) <= day_window
    ]
    previous_total = sum(r["amount_usd"] for r in previous_records)

    if previous_total > 0:
        change_usd = round(current_total - previous_total, 2)
        change_percent = round((current_total - previous_total) / previous_total * 100, 2)
    else:
        change_usd = None
        change_percent = None

    return {
        "month": month,
        "day_window": day_window,
        "current_total_usd": round(current_total, 2),
        "previous_month": previous_month,
        "previous_window_total_usd": round(previous_total, 2),
        "change_usd": change_usd,
        "change_percent": change_percent,
    }


def _service_window_totals(
    billing: list[BillingRecord],
    month: str,
    day_limit: int,
) -> dict[str, float]:
    """Per-service spend within a month, restricted to days 1..day_limit."""
    totals: dict[str, float] = {}
    for record in billing:
        if _month_of(record["date"]) == month and _day_of(record["date"]) <= day_limit:
            totals[record["service"]] = totals.get(record["service"], 0.0) + record["amount_usd"]
    return totals


def get_service_breakdown(
    billing: list[BillingRecord] | None = None,
    month: str | None = None,
) -> dict[str, Any]:
    """Spend per service for a month, with change vs the previous month's same window."""
    billing = billing if billing is not None else load_billing()
    month = month or get_latest_month(billing)

    month_records = [r for r in billing if _month_of(r["date"]) == month]
    if not month_records:
        return {"month": month, "day_window": 0, "total_spend_usd": 0.0, "services": []}

    day_window = max(_day_of(r["date"]) for r in month_records)
    current = _service_window_totals(billing, month, day_window)
    previous_month = _shift_month(month, -1)
    previous = _service_window_totals(billing, previous_month, day_window)

    total = sum(current.values())
    services: list[dict[str, Any]] = []
    for service, spend in sorted(current.items(), key=lambda kv: kv[1], reverse=True):
        prev_spend = previous.get(service, 0.0)
        if prev_spend > 0:
            change_percent = round((spend - prev_spend) / prev_spend * 100, 2)
        else:
            change_percent = None
        services.append({
            "service": service,
            "spend_usd": round(spend, 2),
            "percent_of_total": round(spend / total * 100, 2) if total > 0 else 0.0,
            "change_vs_previous_month_percent": change_percent,
        })

    return {
        "month": month,
        "day_window": day_window,
        "total_spend_usd": round(total, 2),
        "services": services,
    }


# ── Underutilization detection ─────────────────────────────────────────────────

def detect_underutilized(
    resources: list[ResourceRecord] | None = None,
    utilization: list[UtilRecord] | None = None,
) -> list[dict[str, Any]]:
    """Flag resources whose average CPU is below UNDERUTIL_CPU_THRESHOLD.

    Resources without CPU samples (Lambda, S3) are skipped. Savings are recurring
    monthly savings estimated with DOWNSIZE_SAVINGS_FACTOR.
    """
    resources = resources if resources is not None else load_resources()
    utilization = utilization if utilization is not None else load_utilization()

    cpu_samples: dict[str, list[float]] = {}
    for record in utilization:
        if "cpu_percent" in record:
            cpu_samples.setdefault(record["resource_id"], []).append(record["cpu_percent"])

    findings: list[dict[str, Any]] = []
    for resource in resources:
        samples = cpu_samples.get(resource["resource_id"], [])
        if not samples:
            continue
        avg_cpu = statistics.fmean(samples)
        if avg_cpu >= thresholds.UNDERUTIL_CPU_THRESHOLD:
            continue
        savings = resource["monthly_cost_usd"] * thresholds.DOWNSIZE_SAVINGS_FACTOR
        findings.append({
            "finding_id": f"find_underutil_{resource['resource_id']}",
            "finding_type": "underutilized",
            "resource_id": resource["resource_id"],
            "resource_name": resource["name"],
            "service": resource["service"],
            "resource_type": resource["type"],
            "region": resource["region"],
            "savings_type": "monthly",
            "estimated_savings_usd": round(savings, 2),
            "evidence": {
                "avg_cpu_percent": round(avg_cpu, 1),
                "sample_days": len(samples),
                "threshold_percent": thresholds.UNDERUTIL_CPU_THRESHOLD,
                "lookback_days": thresholds.UNDERUTIL_LOOKBACK_DAYS,
                "formula": (
                    "estimated_monthly_savings = monthly_cost_usd × "
                    f"DOWNSIZE_SAVINGS_FACTOR ({thresholds.DOWNSIZE_SAVINGS_FACTOR})"
                ),
            },
        })
    return findings


# ── Spike detection ────────────────────────────────────────────────────────────

def detect_spikes(billing: list[BillingRecord] | None = None) -> list[dict[str, Any]]:
    """Flag days where a service's daily spend exceeds its rolling baseline.

    Baseline = mean and population std of the daily totals over the preceding
    SPIKE_LOOKBACK_DAYS days; a day is flagged when its total exceeds
    mean + SPIKE_STDDEV_MULTIPLIER × std. Days without a complete preceding
    window are skipped — short windows make the gradual cost-growth trend look
    like a spike. Consecutive flagged days are grouped into a single spike
    event per service.
    """
    billing = billing if billing is not None else load_billing()

    daily_by_service: dict[str, dict[str, float]] = {}
    for record in billing:
        service_days = daily_by_service.setdefault(record["service"], {})
        service_days[record["date"]] = service_days.get(record["date"], 0.0) + record["amount_usd"]

    flagged: dict[str, list[dict[str, Any]]] = {}
    for service, day_totals in daily_by_service.items():
        days = sorted(day_totals)
        for index, day in enumerate(days):
            window_start = max(0, index - thresholds.SPIKE_LOOKBACK_DAYS)
            baseline = [day_totals[d] for d in days[window_start:index]]
            if len(baseline) < thresholds.SPIKE_LOOKBACK_DAYS:
                continue
            mean = statistics.fmean(baseline)
            stdev = statistics.pstdev(baseline)
            if stdev == 0:
                continue
            actual = day_totals[day]
            threshold_value = mean + thresholds.SPIKE_STDDEV_MULTIPLIER * stdev
            if actual <= threshold_value:
                continue
            flagged.setdefault(service, []).append({
                "date": day,
                "expected_usd": round(mean, 4),
                "actual_usd": round(actual, 4),
                "deviation_usd": round(actual - mean, 4),
                "z_score": round((actual - mean) / stdev, 2),
            })

    findings: list[dict[str, Any]] = []
    for service, events in flagged.items():
        # Group flagged days into events separated by more than one calendar day.
        grouped: list[list[dict[str, Any]]] = []
        for event in events:
            if grouped and (_parse_date(event["date"]) - _parse_date(grouped[-1][-1]["date"])).days <= 1:
                grouped[-1].append(event)
            else:
                grouped.append([event])
        for group in grouped:
            findings.append({
                "finding_id": f"find_spike_{service}_{group[0]['date']}",
                "finding_type": "spike",
                "resource_id": None,
                "service": service,
                "savings_type": "one_time",
                "estimated_savings_usd": round(sum(day["deviation_usd"] for day in group), 2),
                "evidence": {
                    "days": group,
                    "window_days": thresholds.SPIKE_LOOKBACK_DAYS,
                    "stddev_multiplier": thresholds.SPIKE_STDDEV_MULTIPLIER,
                    "formula": (
                        "one_time_excess = Σ(daily_actual_usd − rolling_mean_usd) "
                        "across flagged days"
                    ),
                },
            })
    return findings


# ── Findings, recommendations, summary ─────────────────────────────────────────

def get_all_findings(
    billing: list[BillingRecord] | None = None,
    resources: list[ResourceRecord] | None = None,
    utilization: list[UtilRecord] | None = None,
) -> list[dict[str, Any]]:
    """Return all findings (underutilized + spike) with a shared detected_at date."""
    billing = billing if billing is not None else load_billing()
    detected_at = max((r["date"] for r in billing), default=None)

    findings = detect_underutilized(resources, utilization)
    findings.extend(detect_spikes(billing))
    for finding in findings:
        finding["detected_at"] = detected_at
    # Stable ordering: underutilized first, then spikes, each by savings descending.
    findings.sort(
        key=lambda f: (f["finding_type"] != "underutilized", -f["estimated_savings_usd"])
    )
    return findings


def build_recommendations(findings: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Turn findings into recommendations, filtered and sorted by estimated savings."""
    recommendations: list[dict[str, Any]] = []
    for finding in findings:
        if finding["finding_type"] == "underutilized":
            recommendations.append({
                "title": (
                    f"Downsize underutilized {finding['service']} resource "
                    f"{finding.get('resource_name') or finding.get('resource_id')}"
                ),
                "description": (
                    f"Average CPU utilization is {finding['evidence']['avg_cpu_percent']}% "
                    f"(threshold {finding['evidence']['threshold_percent']}%), so the "
                    "resource is a candidate for rightsizing."
                ),
                "action_steps": [
                    "Confirm no scheduled jobs or batch workloads run on this resource.",
                    "Snapshot or back up the resource before changing its size.",
                    "Downsize the instance one size lower and keep the configuration otherwise unchanged.",
                    "Monitor CPU utilization for a week after the change.",
                ],
                "calculation_basis": finding["evidence"]["formula"],
            })
        else:  # spike
            days = ", ".join(day["date"] for day in finding["evidence"]["days"])
            recommendations.append({
                "title": f"Investigate {finding['service']} cost spike on {days}",
                "description": (
                    f"Daily {finding['service']} spend exceeded its rolling baseline on "
                    f"{len(finding['evidence']['days'])} day(s); total excess above "
                    "baseline is shown as one-time savings."
                ),
                "action_steps": [
                    "Identify which resource drove the increase using resource-level billing.",
                    "Check for an incident, autoscaling event, or unintended provisioning.",
                    "Confirm whether the excess spend is recoverable or a new baseline.",
                    "Add an alert for daily spend above the rolling baseline.",
                ],
                "calculation_basis": finding["evidence"]["formula"],
            })
        recommendations[-1].update({
            "finding_id": finding["finding_id"],
            "finding_type": finding["finding_type"],
            "resource_id": finding.get("resource_id"),
            "service": finding.get("service"),
            "savings_type": finding["savings_type"],
            "estimated_savings_usd": finding["estimated_savings_usd"],
            "evidence": finding["evidence"],
        })

    minimum = thresholds.SAVINGS_RECOMMENDATION_MIN_USD
    recommendations = [r for r in recommendations if r["estimated_savings_usd"] >= minimum]
    recommendations.sort(key=lambda r: r["estimated_savings_usd"], reverse=True)
    for index, recommendation in enumerate(recommendations, start=1):
        recommendation["recommendation_id"] = f"rec_{index:03d}"
    return recommendations


def get_summary() -> dict[str, Any]:
    """Dashboard summary: month comparison plus findings counts and savings totals."""
    billing = load_billing()
    window = month_window_comparison(billing)
    findings = get_all_findings(billing)

    underutilized = [f for f in findings if f["finding_type"] == "underutilized"]
    spikes = [f for f in findings if f["finding_type"] == "spike"]

    return {
        "current_month": {
            "month": window["month"],
            "total_spend_usd": window["current_total_usd"],
            "change_usd": window["change_usd"],
            "change_percent": window["change_percent"],
        },
        "previous_month": {
            "month": window["previous_month"],
            "total_spend_usd": window["previous_window_total_usd"],
        },
        "comparison_day_window": window["day_window"],
        "comparison_basis": "previous month summed over the same day-of-month window",
        "findings_summary": {
            "underutilized_count": len(underutilized),
            "spike_count": len(spikes),
            "total_monthly_savings_usd": round(
                sum(f["estimated_savings_usd"] for f in underutilized), 2
            ),
            "total_one_time_savings_usd": round(
                sum(f["estimated_savings_usd"] for f in spikes), 2
            ),
        },
    }
