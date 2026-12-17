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

## Infrastructure Cost Estimator (Phase 3)

### Lambda Cost Formula

```
gb_seconds = monthly_requests × (duration_ms / 1000) × (memory_mb / 1024)
compute_cost = gb_seconds × price_per_gb_second
request_cost = (monthly_requests / 1_000_000) × price_per_million_requests
monthly_cost = compute_cost + request_cost
annual_cost = monthly_cost × 12
```

### EC2 Cost Formula

```
monthly_hours = hours_per_day × 30
compute_cost = instance_count × monthly_hours × hourly_rate
storage_cost = storage_gb × price_per_gb_month
monthly_cost = compute_cost + storage_cost
annual_cost = monthly_cost × 12
```

### Break-even

```
monthly_savings = abs(option_a_monthly - option_b_monthly)
break_even_months = transition_cost / monthly_savings  (null if savings = 0)
```

### Assumptions and Disclaimers

Every estimate response includes:
- The catalog version used.
- All input assumptions.
- The formulas applied.
- A disclaimer: "These are illustrative demo values. Not official AWS prices."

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
