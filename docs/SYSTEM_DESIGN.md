# SYSTEM_DESIGN.md — CloudPilot AI Detailed System Design

**Version:** 1.0.0

---

## 1. Cost Analysis Algorithms

### 1.1 Service-Wise Cost Aggregation

**Input:** List of `BillingRecord` for a given `account_id` and date range.
**Output:** `ServiceBreakdown` — spend per service, sorted descending.

**Algorithm:**
```
1. Filter records by account_id and date range.
2. Group records by service field.
3. Sum amount_usd per group.
4. Compute each group's percentage of total.
5. Compute month-over-month change per service (compare current vs previous month totals).
6. Sort by total spend descending.
```

**Edge cases:**
- A service with records in one month but not another returns change_percent = null (not 0%).
- Services with zero spend in the date range are excluded from the breakdown.

---

### 1.2 Monthly Spending Analysis

**Input:** Daily `BillingRecord` list.
**Output:** `MonthlyTrend` — list of `{month: YYYY-MM, total_spend_usd: float}`.

**Algorithm:**
```
1. Group billing records by year-month (truncate date to first of month).
2. Sum amount_usd per group.
3. Sort chronologically.
4. Compute month-over-month delta for each entry.
```

---

### 1.3 Idle Resource Identification

**Definition:** A resource is idle when it shows no meaningful workload activity for the
lookback period. The thresholds indicate negligible activity, not expected zero activity.

**Input:**
- List of `Resource` objects.
- List of `UtilizationMetric` objects for those resources over `IDLE_LOOKBACK_DAYS`.

**Output:** List of `ResourceFinding` with `finding_type = "idle"`.

**Algorithm:**
```
For each resource:
  1. Retrieve utilization metrics for the past IDLE_LOOKBACK_DAYS.
  2. Compute mean_cpu = average of cpu_utilization_percent (skip null values).
  3. Compute mean_network = average of (network_in_mbps + network_out_mbps).
  4. If len(metrics) < IDLE_LOOKBACK_DAYS * 0.7:
       skip (insufficient data — not enough days covered).
  5. If mean_cpu < IDLE_CPU_THRESHOLD AND mean_network < IDLE_NETWORK_THRESHOLD:
       Create finding with:
         severity = "high"
         evidence = {mean_cpu, mean_network, lookback_days, days_with_data}
         estimated_waste = resource.monthly_cost_estimate
```

**Thresholds (from `config/thresholds.py`):**
- `IDLE_CPU_THRESHOLD = 1.0` (percent) — below this is considered idle.
- `IDLE_NETWORK_THRESHOLD = 1.0` (MB/s combined in+out) — below this is idle.
- `IDLE_LOOKBACK_DAYS = 14`.

**Rationale for thresholds:**
1% CPU on a modern instance is effectively idle — monitoring agents, heartbeats, and the
OS itself use more than this. These are starting points; production implementations tune
them per resource type.

**Limitations:**
- Does not check EBS I/O (may catch storage-only workloads if added in future).
- Does not distinguish scheduled batch jobs (a resource that runs every Sunday appears idle Mon–Sat).
- Recommendation must include caveat about verifying scheduled work.

---

### 1.4 Underutilized Resource Identification

**Definition:** A resource is underutilized when its average CPU is above idle but well
below the threshold where the allocated capacity is being used efficiently.

**Input:** Same as idle detection.
**Output:** List of `ResourceFinding` with `finding_type = "underutilized"`.

**Algorithm:**
```
For each resource not already flagged as idle:
  1. Retrieve utilization metrics for UNDERUTIL_LOOKBACK_DAYS.
  2. Compute mean_cpu.
  3. If mean_cpu >= IDLE_CPU_THRESHOLD AND mean_cpu < UNDERUTIL_CPU_THRESHOLD:
       severity = "medium" if mean_cpu < 5.0 else "low"
       Create finding with evidence and downsizing recommendation.
```

**Thresholds:**
- `UNDERUTIL_CPU_THRESHOLD = 10.0` (percent) — below this triggers underutilization finding.
- `UNDERUTIL_LOOKBACK_DAYS = 7`.

**Savings calculation:**
```
downsizing_savings = current_monthly_cost × DOWNSIZE_SAVINGS_FACTOR
DOWNSIZE_SAVINGS_FACTOR = 0.5  (assumption: one size down costs roughly half)
```

This is a conservative, transparent estimate. The response includes the formula and the assumption.

---

### 1.5 Cost Spike Identification (Deterministic)

**Purpose:** Catch sudden, unexpectedly large spend increases. This is a deterministic
statistical method — not ML.

**Input:** Daily `BillingRecord` list for a service.
**Output:** List of `CostAnomaly` with `detection_method = "rolling_stddev"`.

**Algorithm:**
```
For each service:
  1. Create daily time series of amount_usd.
  2. Compute rolling mean and rolling std over SPIKE_LOOKBACK_DAYS.
  3. For each day:
       z_score = (amount - rolling_mean) / rolling_std  (if std > 0)
       If z_score > SPIKE_STDDEV_MULTIPLIER:
         Create CostAnomaly with:
           expected = rolling_mean
           actual = amount
           deviation_usd = amount - rolling_mean
           z_score = z_score
```

**Thresholds:**
- `SPIKE_LOOKBACK_DAYS = 30`
- `SPIKE_STDDEV_MULTIPLIER = 2.0` (flags spend > 2 standard deviations above rolling mean)

**Edge cases:**
- If fewer than 7 days of history precede a record, skip that record (insufficient baseline).
- If rolling std == 0 (all values are identical), skip the z-score check.

---

### 1.6 Potential Savings Calculation

For each finding type:

**Idle resource:**
```
monthly_savings = resource.monthly_cost_estimate
annual_savings = monthly_savings × 12
```

**Underutilized resource:**
```
monthly_savings = resource.monthly_cost_estimate × DOWNSIZE_SAVINGS_FACTOR
annual_savings = monthly_savings × 12
```

**Anomaly (one-time):**
```
recoverable_savings = anomaly.deviation_usd  (the excess above baseline)
Note: this is not recurring savings — it represents the excess spend on the spike day.
```

---

### 1.7 Recommendation Prioritization

**Algorithm:**
```
For each finding f:
  severity_score = {high: 3, medium: 2, low: 1}[f.severity]
  savings_score = normalize(f.estimated_monthly_savings_usd, min=0, max=max_savings_in_set)
                  scaled to 0–10

  priority_score = (severity_score × 30) + (savings_score × 70)
  # Savings weighted 70% — financial impact is the primary driver.
  # Severity weighted 30% — high-severity idle resources surfaced even if savings are modest.

Sort recommendations by priority_score descending.
Filter out recommendations where estimated_monthly_savings < SAVINGS_RECOMMENDATION_MIN_USD.
```

---

## 2. Infrastructure Cost Estimator Formulas

### 2.1 Lambda Cost Formula

**Inputs:**
- `monthly_requests` R
- `avg_duration_ms` D
- `memory_mb` M
- `include_api_gateway` (boolean)
- Pricing from catalog: `request_charge_per_million` r_p, `compute_charge_per_gb_second` c_p

**Formula:**
```
duration_seconds = D / 1000
memory_gb = M / 1024
gb_seconds = R × duration_seconds × memory_gb

billable_requests = max(0, R - free_tier_requests)   # Only if free tier applies
billable_gb_seconds = max(0, gb_seconds - free_tier_gb_seconds)

request_cost = (billable_requests / 1,000,000) × r_p
compute_cost = billable_gb_seconds × c_p

api_gateway_cost = 0
if include_api_gateway:
    api_gateway_cost = (R / 1,000,000) × 3.50  # $3.50 per million requests

monthly_cost = request_cost + compute_cost + api_gateway_cost
annual_cost = monthly_cost × 12
```

**Note on free tier:** For portfolio demonstration purposes, the free tier is not applied
(assumes production account with existing Lambda usage). The form includes a checkbox to
toggle free tier inclusion; both results are shown.

---

### 2.2 EC2 Cost Formula

**Inputs:**
- `instance_type` → `on_demand_hourly_rate` H (from pricing catalog)
- `instance_count` N
- `hours_per_day` h
- `pricing_model` → `discount_multiplier` d
- `storage_gb` S
- `data_transfer_out_gb` T
- `include_load_balancer` (boolean)

**Formula:**
```
monthly_hours = h × 30 × N
compute_cost = monthly_hours × H × d

storage_cost = S × N × ebs_gp3_per_gb_month

data_transfer_cost = T × data_transfer_out_per_gb

load_balancer_cost = 0
if include_load_balancer:
    load_balancer_cost = (24 × 30 × elb_per_hour) + (estimated_lcu × elb_per_lcu_hour)
    # LCU estimate: (peak_requests_per_second / 1000) is used as a proxy for LCU.

monthly_cost = compute_cost + storage_cost + data_transfer_cost + load_balancer_cost
annual_cost = monthly_cost × 12
```

---

### 2.3 Break-Even Calculation

```
monthly_savings = abs(option_a.monthly_cost - option_b.monthly_cost)
total_transition_cost = migration_cost + setup_cost

if monthly_savings == 0:
    break_even_months = null  (never breaks even if same cost)
else:
    break_even_months = total_transition_cost / monthly_savings
    break_even_months = round(break_even_months, 1)
```

If `break_even_months > 60`, append a note: "Break-even exceeds 5 years — transition may not be financially justified unless non-cost factors apply."

---

## 3. ML System Design

### 3.1 Anomaly Detection Pipeline

#### Feature Engineering

Each `BillingRecord` is transformed to a feature vector:

| Feature | Derivation | Rationale |
|---|---|---|
| `normalized_amount` | amount / max_amount_in_service_history | Scale-invariant |
| `day_of_month` | int(date.day) | Captures monthly billing patterns |
| `day_of_week` | int(date.weekday()) | Captures weekend patterns |
| `rolling_7d_mean` | 7-day rolling mean of daily amount | Local baseline |
| `delta_from_rolling_mean` | amount - rolling_7d_mean | Deviation signal |
| `rolling_7d_std` | 7-day rolling std | Volatility context |
| `z_score` | delta / std (if std > 0 else 0) | Standardized deviation |
| `service_encoded` | LabelEncoder on service | Service context |

**Why these features:** The Isolation Forest isolates anomalies by partitioning the feature
space. Without context features (day of month, service, rolling baseline), a legitimate
month-end spike would score as anomalous. These features give the forest context to separate
structural patterns from genuine anomalies.

#### Training Protocol
```
1. Load all billing records for the account.
2. Apply feature engineering to produce feature matrix X.
3. Split: 80% training, 20% evaluation.
4. Fit IsolationForest(n_estimators=100, contamination=0.05, random_state=42).
   contamination=0.05 → expects ~5% of records to be anomalous.
5. Predict anomaly scores on evaluation set.
6. Normalize scores to 0–1 range.
7. Serialize model to backend/ml/models/anomaly_detector.pkl.
```

#### Inference Protocol
```
1. For a new BillingRecord (or batch):
2. Apply same feature engineering.
3. Load serialized model.
4. Call model.decision_function() → raw score.
5. Normalize score.
6. If score >= ANOMALY_SCORE_THRESHOLD (0.6): flag as anomaly.
7. Return AnomalyScore object.
```

#### False Positive Mitigation
- The synthetic data generator includes weekend dips and month-end spikes that are NOT
  labelled as anomalies. The model is expected to learn these as normal patterns.
- The day_of_month and day_of_week features give the model this context.
- If the model still raises false positives on these patterns, the contamination parameter
  should be reduced (fewer expected anomalies = higher bar for flagging).

---

### 3.2 Cost Forecasting Pipeline

#### Input Preparation
```
1. Load all billing records.
2. Group by date, sum amount_usd → daily total spend time series.
3. Format for Prophet: DataFrame with columns ['ds', 'y'].
   ds = date as datetime, y = total_spend_usd.
4. Check: if len(records) < 90: use linear_fallback.
```

#### Prophet Configuration
```python
model = Prophet(
    yearly_seasonality=True,
    weekly_seasonality=True,
    daily_seasonality=False,
    seasonality_mode='multiplicative',  # Cloud costs scale, not shift
    interval_width=0.95,                # 95% prediction interval
    changepoint_prior_scale=0.05,       # Conservative trend changes
)
model.add_seasonality(
    name='monthly',
    period=30.5,
    fourier_order=5
)
```

#### Training and Forecast
```
1. Fit model on training data (all available history minus holdout).
2. Holdout: last 30 days.
3. Create future dataframe for horizon_days.
4. Call model.predict(future).
5. Extract yhat, yhat_lower, yhat_upper.
6. Compute evaluation metrics on holdout:
     MAE = mean(|actual - predicted|)
     RMSE = sqrt(mean((actual - predicted)²))
     MAPE = mean(|actual - predicted| / actual) × 100
```

#### Linear Fallback
```
When fewer than 90 records exist:
1. Fit numpy.polyfit(x=range(n), y=amounts, deg=1) → slope, intercept.
2. Project forward for horizon_days.
3. No prediction intervals (returned as null).
4. Label response with "method": "linear_fallback".
5. Include warning in response: "Insufficient data for statistical forecasting."
```

---

## 4. Data Abstraction Layer Design

### Repository Interfaces (`backend/data/repositories/base.py`)

```python
from abc import ABC, abstractmethod
from typing import Optional
from datetime import date

class BillingRepositoryBase(ABC):
    @abstractmethod
    def get_billing_records(
        self,
        account_id: str,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        service: Optional[str] = None,
    ) -> list[BillingRecord]: ...

    @abstractmethod
    def get_monthly_totals(
        self,
        account_id: str,
        months: int = 12,
    ) -> list[MonthlyTotal]: ...


class ResourceRepositoryBase(ABC):
    @abstractmethod
    def get_resources(
        self,
        account_id: str,
        service: Optional[str] = None,
        region: Optional[str] = None,
    ) -> list[Resource]: ...

    @abstractmethod
    def get_resource_by_id(self, resource_id: str) -> Optional[Resource]: ...


class UtilizationRepositoryBase(ABC):
    @abstractmethod
    def get_metrics(
        self,
        resource_ids: list[str],
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> list[UtilizationMetric]: ...


class PricingCatalogRepositoryBase(ABC):
    @abstractmethod
    def get_pricing(self, service: str) -> PricingCatalog: ...

    @abstractmethod
    def get_all_versions(self) -> list[CatalogVersion]: ...
```

### Concrete JSON Repository

Each concrete class (e.g., `JsonBillingRepository`) loads its JSON file on construction,
validates all records, and stores them in memory as typed objects. No I/O occurs on queries.

### Future AWS Repository

An `AwsBillingRepository` will implement the same interface using `boto3` Cost Explorer calls.
Services import the abstract base and receive the concrete implementation via dependency injection
from `app/main.py`. No engine or service code changes when swapping implementations.

---

## 5. Pricing Engine Design

### PricingEngine (`app/engines/pricing_engine.py`)

```python
class PricingEngine:
    def __init__(self, pricing_repo: PricingCatalogRepositoryBase):
        self._repo = pricing_repo
        self._cache: dict[str, PricingCatalog] = {}

    def get_lambda_pricing(self, region: str = "us-east-1") -> LambdaPricing:
        """Load and return Lambda pricing with regional multiplier applied."""

    def get_ec2_pricing(self, instance_type: str, region: str = "us-east-1") -> EC2InstancePricing:
        """Load EC2 pricing for a specific instance type."""

    def get_ec2_storage_pricing(self, volume_type: str = "gp3") -> float:
        """Return per-GB-month cost for EBS storage."""
```

### Estimator Registry

```python
# app/engines/estimator/__init__.py
ESTIMATOR_REGISTRY: dict[str, type[BaseEstimator]] = {
    "lambda": LambdaEstimator,
    "ec2": EC2Estimator,
}

def get_estimator(architecture: str) -> BaseEstimator:
    if architecture not in ESTIMATOR_REGISTRY:
        raise ValueError(f"Unknown architecture: {architecture}")
    return ESTIMATOR_REGISTRY[architecture]()
```

Adding `fargate` in the future requires only:
1. `app/engines/estimator/fargate_estimator.py` implementing `BaseEstimator`.
2. One line in `ESTIMATOR_REGISTRY`.
No other files change.
