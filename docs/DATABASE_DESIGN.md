# DATABASE_DESIGN.md — CloudPilot AI Data Architecture

**Version:** 1.0.0
**Storage in v1:** JSON files in `backend/data/datasets/`
**Future:** AWS SDK calls via same repository interfaces

---

## 1. Data Model Overview

All data entities are linked by IDs. The relationship chain is:

```
Account
  └── Resources (many per account)
        └── UtilizationMetrics (many time-series records per resource)
  └── BillingRecords (many per account, grouped by service)
        └── links to Resource via resource_id (optional — some billing is account-level)

PricingCatalog (independent — not linked to account data)
EstimationScenario (independent — created by user, not linked to account data)
```

---

## 2. Entity Specifications

### 2.1 Account

**Purpose:** Represents a cloud account. In the synthetic dataset there is one account.
Designed to support multiple accounts in future.

**File:** `backend/data/datasets/accounts.json`

**Fields:**

| Field | Type | Required | Description |
|---|---|---|---|
| `account_id` | string | Yes | Unique identifier. Format: `acc_{uuid4[:8]}` |
| `account_name` | string | Yes | Human-readable name |
| `provider` | string | Yes | Cloud provider. Values: `"aws"` (only in v1) |
| `region` | string | Yes | Primary region. Example: `"us-east-1"` |
| `environment` | string | Yes | `"production"` \| `"staging"` \| `"development"` |
| `created_at` | string (ISO 8601) | Yes | Account creation date |
| `tags` | object | No | Key-value metadata tags |
| `is_synthetic` | boolean | Yes | Always `true` for synthetic data |

**Example:**
```json
{
  "account_id": "acc_a1b2c3d4",
  "account_name": "CloudPilot Demo Account",
  "provider": "aws",
  "region": "us-east-1",
  "environment": "production",
  "created_at": "2023-01-01T00:00:00Z",
  "tags": {"team": "platform", "cost_center": "engineering"},
  "is_synthetic": true
}
```

**Validation:**
- `account_id` must be unique.
- `provider` must be one of the allowed values.
- `region` must be a valid AWS region string.

---

### 2.2 Resource

**Purpose:** Represents a single cloud infrastructure resource.

**File:** `backend/data/datasets/resources.json`

**Fields:**

| Field | Type | Required | Description |
|---|---|---|---|
| `resource_id` | string | Yes | Unique. Format: `res_{service_code}_{uuid4[:8]}` |
| `account_id` | string | Yes | Foreign key → Account |
| `resource_name` | string | Yes | Human-readable name |
| `service` | string | Yes | AWS service identifier (see service codes below) |
| `resource_type` | string | Yes | Specific resource type within the service |
| `region` | string | Yes | AWS region |
| `availability_zone` | string | No | AZ within region |
| `state` | string | Yes | `"running"` \| `"stopped"` \| `"idle"` |
| `instance_type` | string | No | EC2 instance type or Lambda memory config |
| `launch_date` | string (ISO 8601) | Yes | When resource was launched |
| `monthly_cost_estimate` | float | Yes | Approximate monthly cost in USD |
| `tags` | object | No | Key-value metadata |
| `is_synthetic` | boolean | Yes | Always `true` |

**Allowed service codes:**

| Code | Service |
|---|---|
| `ec2` | Amazon EC2 |
| `rds` | Amazon RDS |
| `s3` | Amazon S3 |
| `lambda` | AWS Lambda |
| `elasticache` | Amazon ElastiCache |
| `elb` | Elastic Load Balancing |
| `cloudfront` | Amazon CloudFront |

**Example:**
```json
{
  "resource_id": "res_ec2_f3a9b1c2",
  "account_id": "acc_a1b2c3d4",
  "resource_name": "web-server-prod-01",
  "service": "ec2",
  "resource_type": "t3.medium",
  "region": "us-east-1",
  "availability_zone": "us-east-1a",
  "state": "running",
  "instance_type": "t3.medium",
  "launch_date": "2023-03-15T08:00:00Z",
  "monthly_cost_estimate": 32.11,
  "tags": {"environment": "production", "team": "backend"},
  "is_synthetic": true
}
```

**Validation:**
- `resource_id` must be unique.
- `account_id` must exist in the accounts dataset.
- `service` must be one of the allowed codes.
- `monthly_cost_estimate` must be >= 0.

---

### 2.3 BillingRecord

**Purpose:** Daily cost record per service per account. Provides the time series used for
trend analysis, anomaly detection, and forecasting.

**File:** `backend/data/datasets/billing_records.json`

**Fields:**

| Field | Type | Required | Description |
|---|---|---|---|
| `record_id` | string | Yes | Unique. Format: `bill_{uuid4[:8]}` |
| `account_id` | string | Yes | Foreign key → Account |
| `service` | string | Yes | Service code (same list as Resource.service) |
| `resource_id` | string | No | Foreign key → Resource (null for account-level charges) |
| `date` | string (ISO 8601 date) | Yes | Billing date. Format: `YYYY-MM-DD` |
| `amount_usd` | float | Yes | Daily spend in USD. Must be >= 0 |
| `usage_type` | string | Yes | AWS usage type descriptor |
| `operation` | string | No | Specific AWS operation |
| `region` | string | Yes | Region where cost was incurred |
| `is_synthetic` | boolean | Yes | Always `true` |

**Example:**
```json
{
  "record_id": "bill_7d3e9f1a",
  "account_id": "acc_a1b2c3d4",
  "service": "ec2",
  "resource_id": "res_ec2_f3a9b1c2",
  "date": "2024-03-15",
  "amount_usd": 1.07,
  "usage_type": "BoxUsage:t3.medium",
  "operation": "RunInstances",
  "region": "us-east-1",
  "is_synthetic": true
}
```

**Scale:** The synthetic dataset generates approximately 365 × 7 services = ~2,555 records per year.

**Validation:**
- `amount_usd` must be >= 0.
- `date` must be a valid date string in `YYYY-MM-DD` format.
- `account_id` must exist.
- `service` must be a valid service code.

---

### 2.4 UtilizationMetric

**Purpose:** Daily average utilization metrics per resource. Provides the data for idle
and underutilization detection.

**File:** `backend/data/datasets/utilization_metrics.json`

**Fields:**

| Field | Type | Required | Description |
|---|---|---|---|
| `metric_id` | string | Yes | Unique. Format: `util_{uuid4[:8]}` |
| `resource_id` | string | Yes | Foreign key → Resource |
| `account_id` | string | Yes | Foreign key → Account |
| `date` | string (ISO 8601 date) | Yes | Metric date |
| `cpu_utilization_percent` | float | No | Average CPU %. 0–100. Null for non-compute resources. |
| `memory_utilization_percent` | float | No | Average memory %. 0–100. Null if not available. |
| `network_in_mbps` | float | No | Average inbound network MB/s |
| `network_out_mbps` | float | No | Average outbound network MB/s |
| `disk_read_ops` | float | No | Average disk read IOPS |
| `disk_write_ops` | float | No | Average disk write IOPS |
| `connection_count` | integer | No | Average active connections (RDS, ElastiCache) |
| `is_synthetic` | boolean | Yes | Always `true` |

**Example:**
```json
{
  "metric_id": "util_8c2d4e5f",
  "resource_id": "res_ec2_f3a9b1c2",
  "account_id": "acc_a1b2c3d4",
  "date": "2024-03-15",
  "cpu_utilization_percent": 3.2,
  "memory_utilization_percent": 18.5,
  "network_in_mbps": 0.12,
  "network_out_mbps": 0.08,
  "disk_read_ops": 45.0,
  "disk_write_ops": 12.0,
  "connection_count": null,
  "is_synthetic": true
}
```

**Scale:** One record per resource per day. For 20 resources over 365 days = 7,300 records.

**Validation:**
- All percentage fields must be 0–100 if present.
- `resource_id` must exist in the resources dataset.

---

### 2.5 PricingCatalog (Lambda)

**Purpose:** Authoritative pricing data for Lambda cost estimation.

**File:** `backend/data/pricing/lambda_pricing.json`

**Fields:**

| Field | Type | Description |
|---|---|---|
| `catalog_id` | string | `"lambda_pricing"` |
| `version` | string | Semver. Example: `"1.0.0"` |
| `effective_date` | string | Date this pricing was recorded |
| `provider` | string | `"aws"` |
| `service` | string | `"lambda"` |
| `disclaimer` | string | Required disclaimer text |
| `pricing` | object | See below |

**Pricing sub-object:**
```json
{
  "request_charge_per_million": 0.20,
  "compute_charge_per_gb_second": 0.0000166667,
  "free_tier_requests_per_month": 1000000,
  "free_tier_gb_seconds_per_month": 400000,
  "min_duration_ms": 1,
  "max_duration_ms": 900000,
  "memory_options_mb": [128, 256, 512, 1024, 2048, 3008],
  "regions": {
    "us-east-1": {"multiplier": 1.0},
    "us-west-2": {"multiplier": 1.0},
    "eu-west-1": {"multiplier": 1.1}
  }
}
```

---

### 2.6 PricingCatalog (EC2)

**Purpose:** Authoritative pricing data for EC2 cost estimation.

**File:** `backend/data/pricing/ec2_pricing.json`

**Fields:** Same envelope as Lambda. The `pricing` sub-object contains:

```json
{
  "instance_types": {
    "t3.micro":   {"vcpu": 2, "memory_gb": 1,   "on_demand_hourly_usd": 0.0104},
    "t3.small":   {"vcpu": 2, "memory_gb": 2,   "on_demand_hourly_usd": 0.0208},
    "t3.medium":  {"vcpu": 2, "memory_gb": 4,   "on_demand_hourly_usd": 0.0416},
    "t3.large":   {"vcpu": 2, "memory_gb": 8,   "on_demand_hourly_usd": 0.0832},
    "m5.large":   {"vcpu": 2, "memory_gb": 8,   "on_demand_hourly_usd": 0.096},
    "m5.xlarge":  {"vcpu": 4, "memory_gb": 16,  "on_demand_hourly_usd": 0.192},
    "m5.2xlarge": {"vcpu": 8, "memory_gb": 32,  "on_demand_hourly_usd": 0.384},
    "c5.large":   {"vcpu": 2, "memory_gb": 4,   "on_demand_hourly_usd": 0.085},
    "c5.xlarge":  {"vcpu": 4, "memory_gb": 8,   "on_demand_hourly_usd": 0.17}
  },
  "pricing_models": {
    "on_demand": {"discount_multiplier": 1.0},
    "reserved_1yr": {"discount_multiplier": 0.60},
    "reserved_3yr": {"discount_multiplier": 0.40},
    "spot": {"discount_multiplier": 0.30, "note": "Variable — 30% is illustrative only"}
  },
  "ebs_gp3_per_gb_month_usd": 0.08,
  "data_transfer_out_per_gb_usd": 0.09,
  "elb_per_hour_usd": 0.008,
  "elb_per_lcu_hour_usd": 0.008
}
```

---

### 2.7 EstimationScenario

**Purpose:** Records a user-submitted estimator request for reference in the response.
Not persisted in v1 (created and returned in-memory per request).

**Fields:**

| Field | Type | Description |
|---|---|---|
| `scenario_id` | string | UUID generated per request |
| `name` | string | User-supplied scenario name |
| `created_at` | string | ISO 8601 timestamp |
| `architecture_a` | string | First option. Example: `"lambda"` |
| `architecture_b` | string | Second option. Example: `"ec2"` |
| `workload` | object | Shared workload assumptions |
| `architecture_a_params` | object | Architecture-specific params for option A |
| `architecture_b_params` | object | Architecture-specific params for option B |
| `migration_params` | object | Migration cost assumptions |

---

## 3. Synthetic Dataset Design

### 3.1 Generator Strategy

The generator creates internally consistent data with deliberate patterns that produce
meaningful analysis results. Random values always use the configured seed.

**Deliberate patterns in the synthetic dataset:**

| Pattern | Purpose |
|---|---|
| 2 resources with CPU < 1% and network < 1 MB/s for 14+ days | Triggers idle detection |
| 4 resources with CPU between 1–10% for 7+ days | Triggers underutilization |
| 3 billing record spikes > 2 std deviations | Triggers spike and anomaly detection |
| Gradual upward cost trend over 12 months | Demonstrates forecasting trend capture |
| Monthly cost seasonality (mid-month higher) | Demonstrates seasonality in forecasting |
| Weekend dip pattern in EC2 compute costs | Tests anomaly false-positive resistance |

### 3.2 Generated Resource Inventory (20 resources)

| Count | Service | Types |
|---|---|---|
| 5 | EC2 | 2× t3.medium (1 idle), 2× m5.large (1 underutilized), 1× c5.xlarge |
| 3 | RDS | 1× db.t3.medium (idle), 1× db.m5.large (underutilized), 1× db.r5.large |
| 3 | S3 | Standard buckets with varying storage volumes |
| 3 | Lambda | Functions with varying invocation patterns |
| 2 | ElastiCache | 1× cache.t3.micro (underutilized), 1× cache.m5.large |
| 2 | ELB | Application Load Balancers |
| 2 | CloudFront | Distributions |

### 3.3 Billing Record Generation Logic

For each resource-day combination:
1. Start with a base daily cost derived from `monthly_cost_estimate / 30`.
2. Apply a gradual monthly growth multiplier: `1 + (month_index × 0.015)`.
3. Apply a seasonal day-of-month multiplier (sinusoidal, peak around day 15).
4. Apply weekend reduction for compute resources (EC2, Lambda): 0.6× on Saturday/Sunday.
5. Add Gaussian noise: `base × N(0, 0.05)`.
6. For the three designated spike days: multiply by a spike factor of 4–8×.

Formula:
```
daily_cost = base_daily
           × growth_factor(month)
           × seasonal_factor(day_of_month)
           × weekend_factor(day_of_week, service)
           × (1 + noise)
           × spike_multiplier_if_spike_day
```

### 3.4 Utilization Metric Generation Logic

For each resource-day:
- Normal resources: CPU mean 25–60%, noise ±10%.
- Idle resources: CPU mean 0.3%, noise ±0.2%. Network mean 0.5 MB/s.
- Underutilized resources: CPU mean 4–8%, noise ±2%.
- Weekend reduction: multiply CPU by 0.4 on weekends for all compute resources.

---

## 4. Data Validation Requirements

All repositories must validate records on load. Invalid records are logged and skipped
(not propagated to engines). Validation failures are surfaced in the health check endpoint.

Validation rules:
- All required fields present and of correct type.
- All foreign key references exist in their parent dataset.
- No negative cost amounts.
- No utilization percentages outside 0–100.
- Dates must be parseable ISO 8601 strings.
- `is_synthetic` must be `true` on all synthetic records.

---

## 5. Data Source Labeling

Every API response includes a `metadata.data_source` field:

```json
{
  "success": true,
  "data": { ... },
  "metadata": {
    "data_source": "synthetic",
    "generated_at": "2024-01-15T10:30:00Z",
    "request_id": "uuid"
  }
}
```

This is enforced at the service layer, not the API layer, so it cannot be omitted.
