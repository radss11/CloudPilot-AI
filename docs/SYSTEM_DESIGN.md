# SYSTEM_DESIGN.md — CloudPilot AI System Design

**Version:** 2.0 (simplified)

---

## Cost Analysis (Phase 2)

### Spending Aggregation

Group billing records by month and by service. Compute totals and month-over-month change.
Return sorted by spend descending.

### Underutilization Detection

For each resource with utilization data:
- Compute average CPU over the available history.
- If average CPU < `UNDERUTIL_CPU_THRESHOLD` (default 20%), flag as underutilized.
- Estimated waste = resource monthly cost × 0.5 (assumption: one size down costs roughly half).

Threshold lives in `config/thresholds.py`, not hardcoded.

### Spike Detection

For each service's monthly spend series:
- Compute rolling mean and standard deviation over the preceding months.
- If a month's spend exceeds `mean + (SPIKE_STDDEV_MULTIPLIER × std)`, flag it as a spike.
- Default multiplier: 2.0 (configurable in `config/thresholds.py`).

### Recommendations

For each finding, generate a recommendation with:
- Title and description.
- The evidence that triggered it (e.g. avg CPU = 4%).
- Estimated monthly savings.
- Simple action steps.

Sort by estimated savings descending. Omit recommendations below `SAVINGS_MIN_USD`.

---

## Infrastructure Cost Estimator (implemented in T3.1)

All calculations run in `decimal.Decimal` (catalog floats converted via `str`); money is
rounded to cents only for presentation, and annual figures derive from the unrounded
monthly amounts. Rates come exclusively from the pricing catalogs via
`backend/data/loader.py::load_pricing`.

### EC2 Cost Formula

```
compute_cost  = monthly_running_hours × instance_count × hourly_rate
storage_cost  = storage_gb_total × gp3_price_per_gb_month   # storage_gb is total provisioned
transfer_cost = data_transfer_out_gb × egress_price_per_gb
monthly_recurring = compute + storage + transfer (+ extra_monthly_usd)
annual_recurring  = monthly_recurring × 12
first_year_total  = annual_recurring + one_time_usd
```

### Lambda Cost Formula

```
duration_seconds = average_duration_ms / 1000                  # converted exactly once
gb_seconds       = monthly_invocations × duration_seconds × memory_gb  # memory_gb from catalog
compute_cost     = gb_seconds × price_per_gb_second
request_cost     = (monthly_invocations / 1_000_000) × price_per_million_requests
monthly_recurring = compute_cost + request_cost (+ extra_monthly_usd)
annual_recurring  = monthly_recurring × 12
```

The free tier is not applied; average duration is assumed constant.

### S3 Cost Formula

```
storage_cost      = storage_gb × storage_per_gb_month_usd(storage_class)
monthly_recurring = storage_cost (+ extra_monthly_usd)
```

Request charges, retrieval fees, Intelligent-Tiering monitoring, and minimum-duration
surcharges are excluded and documented as such.

### RDS Cost Formula

```
compute_cost = monthly_running_hours × instance_count × hourly_rate
storage_cost = storage_gb_total × gp2_price_per_gb_month
monthly_recurring = compute + storage (+ extra_monthly_usd)
```

Single-AZ MySQL on-demand; Multi-AZ, I/O, and backup charges are excluded and documented.

### Comparison and Break-even (exactly two alternatives)

```
difference_usd      = target_monthly − baseline_monthly
percent_difference  = difference / baseline_monthly × 100       (null if baseline = 0)
monthly_savings_usd = baseline_monthly − target_monthly        (negative if target costs more)
annual_savings_usd  = monthly_savings × 12
target_first_year    = target_annual + target_one_time + migration_one_time
break_even_months   = migration_one_time / monthly_savings     (only when savings > 0)
```

Zero or negative savings return `break_even_months = null` with status
`no_recurring_savings` and an explanatory note. Migration cost stays one-time and never
merges into recurring savings.

### Validation

Hours are capped at 744 per month; durations, invocations, storage, counts, and migration
costs must satisfy their Pydantic constraints. Unsupported catalog configurations raise
`ValueError`, surfaced as 422 `UNSUPPORTED_CONFIGURATION` listing the supported values.

### Assumptions and Disclaimers

Every estimate response includes:
- Catalog-versioned pricing sources (e.g. `ec2_pricing v1.0.0 — illustrative demo values`).
- All input assumptions.
- The formulas applied, as line-item breakdown details with units and rates.
- A disclaimer: "Prices are illustrative demo values for portfolio use only; not official AWS prices."
- Currency (USD), region (ap-south-1), and one-time versus recurring separation.

---

## ML (Phase 4 — deferred, evaluate before implementing)

### Anomaly Detection

Evaluate whether the statistical spike detector (rolling mean + std) is sufficient before
adding ML. If ML is justified, use Isolation Forest with simple features:
day-of-month, normalized spend amount, rolling mean delta.

### Forecasting

Evaluate whether a simple linear trend projection is sufficient before adding Prophet.
Prophet adds significant dependency weight (Stan/cmdstanpy compiler requirement).
If used, configure with weekly and monthly seasonality and 95% prediction intervals.
Fall back to linear projection if fewer than 90 days of history are available.
