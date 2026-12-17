# API_DOCUMENTATION.md — CloudPilot AI REST API

**Base URL:** `http://localhost:8000/api/v1`
**Format:** JSON
**Auth:** None in v1

---

## Standard Response Envelope

All responses use this shape:

**Success:**
```json
{
  "success": true,
  "data": { ... },
  "metadata": {
    "data_source": "synthetic",
    "request_id": "uuid",
    "timestamp": "2024-01-15T10:30:00Z"
  }
}
```

**Error:**
```json
{
  "success": false,
  "error": { "code": "VALIDATION_ERROR", "message": "...", "detail": null },
  "metadata": { "request_id": "uuid", "timestamp": "..." }
}
```

---

## Health

### GET /health

Returns API status and configuration summary.

**Response `data`:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "environment": "development",
  "data_source": "synthetic"
}
```

Note: `datasets` and `ml_models` keys are intentionally not part of the health payload in
the simplified scope; the endpoint reports status, version, environment, and data source.

---

## Dashboard (implemented in T2.1)

### GET /dashboard/summary

Top-level spend metrics plus finding counts and savings totals (monthly and one-time
savings are reported separately and never merged).

**Response `data`:**
```json
{
  "current_month": {
    "month": "2024-09",
    "total_spend_usd": 455.28,
    "change_usd": -21.98,
    "change_percent": -4.59
  },
  "previous_month": {
    "month": "2024-08",
    "total_spend_usd": 477.26
  },
  "comparison_day_window": 28,
  "comparison_basis": "previous month summed over the same day-of-month window",
  "findings_summary": {
    "underutilized_count": 1,
    "spike_count": 1,
    "total_monthly_savings_usd": 16.7,
    "total_one_time_savings_usd": 9.98
  }
}
```

`current_month` is the latest month present in the billing data. The month-over-month
change compares like-for-like days: September 1–28 against August 1–28
(`comparison_day_window` records the day count used).

### GET /dashboard/spending-history

**Query params:** `months` (int, default 3, range 1–24; 422 outside the range).

Returns monthly totals for the requested window plus the full daily totals series that
backs the frontend spending trend chart.

**Response `data`:**
```json
{
  "months_returned": 3,
  "months": [
    {"month": "2024-07", "total_spend_usd": 438.10},
    {"month": "2024-08", "total_spend_usd": 470.44},
    {"month": "2024-09", "total_spend_usd": 455.28}
  ],
  "daily_totals": [
    {"date": "2024-07-01", "amount_usd": 4.83},
    {"date": "2024-07-02", "amount_usd": 4.83}
  ]
}
```

`daily_totals` covers every day present in the dataset (90 entries for the demo data).

### GET /dashboard/service-breakdown

**Query params:** `month` (`YYYY-MM`, optional; defaults to the latest month present in
the billing data; 422 for malformed values such as `2024-13` or `august`).

**Response `data`:**
```json
{
  "month": "2024-09",
  "day_window": 28,
  "total_spend_usd": 455.28,
  "services": [
    {"service": "ec2", "spend_usd": 168.39, "percent_of_total": 37.0,
     "change_vs_previous_month_percent": -8.12},
    {"service": "rds", "spend_usd": 135.21, "percent_of_total": 29.7,
     "change_vs_previous_month_percent": 1.4},
    {"service": "s3", "spend_usd": 84.31, "percent_of_total": 18.5,
     "change_vs_previous_month_percent": 1.9},
    {"service": "lambda", "spend_usd": 67.37, "percent_of_total": 14.8,
     "change_vs_previous_month_percent": 2.3}
  ]
}
```

Services are sorted by spend descending. `change_vs_previous_month_percent` compares the
same day-of-month window in the previous month; it is `null` when the service had no
spend in that window. Months with no billing data return `total_spend_usd: 0.0` and an
empty `services` list.

---

## Optimizer (implemented in T2.1)

### GET /optimizer/findings

**Query params:**
- `finding_type` — `all` (default), `underutilized`, or `spike`; 422 for any other value.
- `min_savings_usd` — float ≥ 0 (default 0.0); filters findings by estimated savings.

**Response `data`:**
```json
{
  "finding_count": 2,
  "total_monthly_savings_usd": 16.7,
  "total_one_time_savings_usd": 9.98,
  "findings": [
    {
      "finding_id": "find_underutil_res_ec2_web_staging",
      "finding_type": "underutilized",
      "resource_id": "res_ec2_web_staging",
      "resource_name": "web-server-staging",
      "service": "ec2",
      "resource_type": "t3.medium",
      "region": "ap-south-1",
      "savings_type": "monthly",
      "estimated_savings_usd": 16.7,
      "detected_at": "2024-09-28",
      "evidence": {
        "avg_cpu_percent": 6.1,
        "sample_days": 90,
        "threshold_percent": 10.0,
        "lookback_days": 7,
        "formula": "estimated_monthly_savings = monthly_cost_usd × DOWNSIZE_SAVINGS_FACTOR (0.5)"
      }
    },
    {
      "finding_id": "find_spike_ec2_2024-08-19",
      "finding_type": "spike",
      "resource_id": null,
      "service": "ec2",
      "savings_type": "one_time",
      "estimated_savings_usd": 9.98,
      "detected_at": "2024-09-28",
      "evidence": {
        "days": [
          {"date": "2024-08-19", "expected_usd": 2.27, "actual_usd": 5.71,
           "deviation_usd": 3.44, "z_score": 3.3}
        ],
        "window_days": 30,
        "stddev_multiplier": 2.0,
        "formula": "one_time_excess = Σ(daily_actual_usd − rolling_mean_usd) across flagged days"
      }
    }
  ]
}
```

`spike` findings group consecutive flagged days into a single event; the `days` array
lists each flagged date with its baseline, actual spend, deviation, and z-score.
Savings totals are always split into `total_monthly_savings_usd` (underutilized
resources) and `total_one_time_savings_usd` (spikes).

### GET /optimizer/recommendations

**Query params:** `limit` (int, default 20, range 1–50; 422 outside the range).

**Response `data`:**
```json
{
  "recommendation_count": 1,
  "total_monthly_savings_usd": 16.7,
  "total_one_time_savings_usd": 0.0,
  "recommendations": [
    {
      "recommendation_id": "rec_001",
      "title": "Downsize underutilized ec2 resource web-server-staging",
      "description": "Average CPU utilization is 6.1% (threshold 10.0%), so the resource is a candidate for rightsizing.",
      "finding_id": "find_underutil_res_ec2_web_staging",
      "finding_type": "underutilized",
      "resource_id": "res_ec2_web_staging",
      "service": "ec2",
      "savings_type": "monthly",
      "estimated_savings_usd": 16.7,
      "evidence": {"avg_cpu_percent": 6.1, "sample_days": 90, "threshold_percent": 10.0},
      "action_steps": [
        "Confirm no scheduled jobs or batch workloads run on this resource.",
        "Snapshot or back up the resource before changing its size.",
        "Downsize the instance one size lower and keep the configuration otherwise unchanged.",
        "Monitor CPU utilization for a week after the change."
      ],
      "calculation_basis": "estimated_monthly_savings = monthly_cost_usd × DOWNSIZE_SAVINGS_FACTOR (0.5)"
    }
  ]
}
```

Recommendations are sorted by estimated savings descending. Items whose estimated
savings fall below `SAVINGS_RECOMMENDATION_MIN_USD` (10.0, from
`backend/app/config/thresholds.py`) are omitted — which is why the demo dataset's spike
finding (one-time savings of $9.98) appears under `/optimizer/findings` but not among
recommendations. Totals are again reported per savings category.

---

## Estimator (Phase 3)

### POST /estimator/compare

Accept workload parameters, return cost comparison between Lambda and EC2.

**Request body** (simplified):
```json
{
  "scenario_name": "API Migration",
  "monthly_requests": 10000000,
  "avg_duration_ms": 200,
  "memory_mb": 512,
  "ec2_instance_type": "t3.medium",
  "ec2_instance_count": 2,
  "ec2_hours_per_day": 24,
  "storage_gb": 100,
  "migration_cost_usd": 5000
}
```

**Response `data`** includes per-option breakdown, cost difference, break-even, disclaimer,
catalog version, and all assumptions used.

### GET /estimator/architectures

Lists supported architecture options with their required parameters.

---

## Anomalies (Phase 4 — if implemented)

### GET /anomalies

Returns flagged billing anomalies. Query params: `service`, `start_date`, `end_date`.

---

## Forecasts (Phase 4 — if implemented)

### GET /forecasts/spending

Returns spending forecast. Query params: `horizon_days` (default 90).

---

## Error Codes

| Code | HTTP | Meaning |
|---|---|---|
| `VALIDATION_ERROR` | 422 | Request validation failed |
| `NOT_FOUND` | 404 | Entity not found |
| `PRICING_UNAVAILABLE` | 503 | Pricing catalog cannot be loaded |
| `INTERNAL_ERROR` | 500 | Unexpected server error |
