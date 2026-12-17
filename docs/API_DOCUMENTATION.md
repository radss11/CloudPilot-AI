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

## Estimator (implemented in T3.1)

All amounts are USD for region `ap-south-1`, computed from the illustrative pricing
catalogs. Every response carries `currency`, `region`, catalog-versioned
`pricing_sources`, and the disclaimer that prices are illustrative demo values, not
official AWS prices. Calculations use decimal arithmetic internally and round to cents
only for presentation.

### POST /estimator/estimate

Body is one of four `kind`-discriminated inputs. Shared optional fields on every kind:
`name` (label), `extra_monthly_usd` (additional recurring cost), `extra_one_time_usd`
(additional one-time cost) — both ≥ 0 and reported separately from the primary estimate.

- `{"kind": "ec2", "instance_type", "monthly_running_hours" (0 < h ≤ 744),
  "instance_count" (1–100, default 1), "storage_gb" (total provisioned gp3, ≥ 0),
  "data_transfer_out_gb" (default 0)}`
- `{"kind": "lambda", "monthly_invocations" (> 0), "memory_mb" (catalog value),
  "average_duration_ms" (0 < ms ≤ 900000)}`
- `{"kind": "s3", "storage_class" (catalog class id), "storage_gb" (≥ 0)}`
- `{"kind": "rds", "instance_class" (catalog value), "monthly_running_hours" (≤ 744),
  "instance_count" (default 1), "storage_gb" (total gp2, ≥ 0)}`

**Response `data`:**
```json
{
  "kind": "ec2",
  "name": "EC2 t3.medium × 2",
  "label": "EC2 t3.medium × 2",
  "monthly_recurring_usd": 82.49,
  "annual_recurring_usd": 989.87,
  "one_time_usd": 0.0,
  "first_year_total_usd": 989.87,
  "cost_breakdown": [
    {"item": "Compute", "monthly_usd": 67.74, "annual_usd": 812.88,
     "detail": "0.0464 USD/hour × 2 instance(s) × 730.0 running hours/month"},
    {"item": "Storage (EBS gp3)", "monthly_usd": 9.28, "annual_usd": 111.36,
     "detail": "100.0 GB total provisioned × 0.0928 USD/GB-month"},
    {"item": "Data transfer out", "monthly_usd": 5.47, "annual_usd": 65.64,
     "detail": "50.0 GB × 0.1093 USD/GB"}
  ],
  "assumptions": ["On-demand pricing; illustrative demo values for ap-south-1."],
  "currency": "USD",
  "region": "ap-south-1",
  "pricing_sources": ["ec2_pricing v1.0.0 — illustrative demo values"],
  "disclaimer": "Prices are illustrative demo values for portfolio use only; not official AWS prices."
}
```

Formulas: EC2 compute = hours × instance_count × hourly rate; storage and transfer use
the catalog per-GB rates. Lambda converts milliseconds to seconds once, then
`gb_seconds = invocations × duration_s × memory_gb`, compute = gb_seconds × the
per-GB-second rate, requests = invocations ÷ 1,000,000 × the per-million rate; the free
tier is not applied. S3 returns storage cost only — request, retrieval, monitoring, and
minimum-duration charges are documented as excluded. RDS covers Single-AZ compute plus
gp2 storage; Multi-AZ, I/O, and backup charges are documented as excluded.

### POST /estimator/compare

Compares exactly two alternatives (list length must be 2). The first entry is the
baseline, the second the target; alternatives may mix kinds. Adds a top-level
`migration_one_time_usd` (≥ 0).

**Request body shape:** `{"alternatives": [<estimate input>, <estimate input>],
"migration_one_time_usd": 500.0}` — each alternative accepts the same fields as
`/estimate`, including `name` and the supporting-cost fields.

**Response `data`:**
```json
{
  "baseline_name": "EC2 baseline",
  "target_name": "Lambda target",
  "alternatives": [
    {"name": "EC2 baseline", "kind": "ec2", "monthly_recurring_usd": 33.87,
     "annual_recurring_usd": 406.46, "one_time_usd": 0.0, "first_year_total_usd": 406.46},
    {"name": "Lambda target", "kind": "lambda", "monthly_recurring_usd": 1.87,
     "annual_recurring_usd": 22.4, "one_time_usd": 0.0, "first_year_total_usd": 22.4}
  ],
  "monthly_difference_usd": -32.01,
  "percent_difference": -94.49,
  "lower_cost_alternative": "Lambda target",
  "monthly_savings_usd": 32.01,
  "annual_savings_usd": 384.06,
  "migration_one_time_usd": 500.0,
  "target_first_year_with_migration_usd": 522.4,
  "break_even_months": 15.62,
  "break_even_status": "achieves_savings",
  "break_even_note": "Break-even = migration cost (500.0 USD) ÷ monthly savings (32.01 USD).",
  "currency": "USD",
  "region": "ap-south-1",
  "pricing_sources": ["ec2_pricing v1.0.0 — illustrative demo values",
                       "lambda_pricing v1.0.0 — illustrative demo values"],
  "disclaimer": "Prices are illustrative demo values for portfolio use only; not official AWS prices."
}
```

Semantics: `monthly_difference_usd` = target − baseline (negative when the target is
cheaper); `monthly_savings_usd` = baseline − target, so a more expensive target yields a
negative savings figure. `percent_difference` is relative to the baseline monthly cost.
Break-even is returned only when the target reduces the recurring monthly cost and a
migration cost was supplied; identical alternatives or a costlier target return
`break_even_months: null` with `break_even_status: "no_recurring_savings"` and an
explanatory `break_even_note`. The one-time migration cost never merges into recurring
savings.

### GET /estimator/architectures

Catalog-backed option lists for building the estimator form.

**Response `data`:**
```json
{
  "currency": "USD",
  "region": "ap-south-1",
  "options": {
    "ec2": {"instance_types": ["t3.micro", "t3.small", "t3.medium", "t3.large", "m5.large"],
            "storage_per_gb_month_usd": 0.0928,
            "data_transfer_out_per_gb_usd": 0.1093,
            "input_fields": ["instance_type", "monthly_running_hours", "instance_count",
                             "storage_gb", "data_transfer_out_gb",
                             "extra_monthly_usd", "extra_one_time_usd"]},
    "lambda": {"memory_options": [{"memory_mb": 128, "memory_gb": 0.125},
                                   {"memory_mb": 512, "memory_gb": 0.5}],
               "compute_per_gb_second_usd": 0.0000166667,
               "requests_per_million_usd": 0.2,
               "input_fields": ["monthly_invocations", "memory_mb", "average_duration_ms",
                                "extra_monthly_usd", "extra_one_time_usd"]},
    "s3": {"storage_classes": [{"class_id": "standard", "storage_class": "S3 Standard",
                                 "storage_per_gb_month_usd": 0.025}],
           "input_fields": ["storage_class", "storage_gb",
                            "extra_monthly_usd", "extra_one_time_usd"]},
    "rds": {"instance_classes": ["db.t3.micro", "db.t3.medium", "db.m5.large"],
            "storage_per_gb_month_usd": 0.138,
            "input_fields": ["instance_class", "monthly_running_hours", "instance_count",
                             "storage_gb", "extra_monthly_usd", "extra_one_time_usd"]}
  },
  "pricing_sources": ["ec2_pricing v1.0.0 — illustrative demo values"],
  "disclaimer": "Prices are illustrative demo values for portfolio use only; not official AWS prices."
}
```

`lambda.memory_options` lists all four catalog configurations and `s3.storage_classes`
lists all six catalog classes; both arrays are abbreviated above.

**Estimator error responses:** invalid bodies (unknown `kind`, out-of-range hours,
non-positive durations or invocations, negative quantities or migration cost, wrong
alternative count) return 422 `VALIDATION_ERROR`; unsupported instance types, memory
sizes, storage classes, or database classes return 422 `UNSUPPORTED_CONFIGURATION`
with a message listing the supported values.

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
| `UNSUPPORTED_CONFIGURATION` | 422 | Estimator input names a configuration absent from the pricing catalogs |
| `NOT_FOUND` | 404 | Entity not found |
| `PRICING_UNAVAILABLE` | 503 | Pricing catalog cannot be loaded |
| `INTERNAL_ERROR` | 500 | Unexpected server error |
