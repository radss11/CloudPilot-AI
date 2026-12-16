# API_DOCUMENTATION.md — CloudPilot AI REST API

**Version:** 1.0.0
**Base URL (development):** `http://localhost:8000/api/v1`
**Base URL (production):** Configured via `API_PREFIX` environment variable
**Format:** JSON
**Authentication:** None in v1

---

## 1. Standard Response Envelope

Every response (success or error) uses this envelope:

**Success:**
```json
{
  "success": true,
  "data": { ... },
  "metadata": {
    "data_source": "synthetic",
    "request_id": "550e8400-e29b-41d4-a716-446655440000",
    "timestamp": "2024-01-15T10:30:00Z",
    "duration_ms": 42
  }
}
```

**Error:**
```json
{
  "success": false,
  "error": {
    "code": "RESOURCE_NOT_FOUND",
    "message": "No resources found for account_id: acc_001",
    "detail": null
  },
  "metadata": {
    "request_id": "550e8400-e29b-41d4-a716-446655440000",
    "timestamp": "2024-01-15T10:30:00Z"
  }
}
```

---

## 2. Health Endpoints

### GET /health

**Purpose:** Confirm the API is running and data is accessible.

**Request:** No parameters.

**Response (200):**
```json
{
  "success": true,
  "data": {
    "status": "healthy",
    "version": "1.0.0",
    "data_source": "synthetic",
    "datasets": {
      "accounts": {"loaded": true, "record_count": 1},
      "resources": {"loaded": true, "record_count": 20},
      "billing_records": {"loaded": true, "record_count": 2555},
      "utilization_metrics": {"loaded": true, "record_count": 7300},
      "pricing_lambda": {"loaded": true, "version": "1.0.0"},
      "pricing_ec2": {"loaded": true, "version": "1.0.0"}
    },
    "ml_models": {
      "anomaly_detector": {"loaded": true, "trained": true},
      "forecaster": {"loaded": false, "reason": "trained on first request"}
    }
  },
  "metadata": { ... }
}
```

**Error responses:**
- `503` if any required dataset fails to load.

---

## 3. Dashboard Endpoints

### GET /dashboard/summary

**Purpose:** Return the top-level metrics for the overview page.

**Query parameters:** None.

**Response (200):**
```json
{
  "success": true,
  "data": {
    "current_month": {
      "month": "2024-03",
      "total_spend_usd": 12847.32,
      "spend_change_usd": 834.21,
      "spend_change_percent": 6.9
    },
    "previous_month": {
      "month": "2024-02",
      "total_spend_usd": 12013.11
    },
    "ytd_spend_usd": 38241.87,
    "findings_summary": {
      "idle_resource_count": 2,
      "underutilized_resource_count": 4,
      "anomaly_count": 3,
      "total_estimated_savings_usd": 1420.00
    },
    "top_service_by_spend": "ec2",
    "top_service_spend_usd": 5231.44
  },
  "metadata": { ... }
}
```

---

### GET /dashboard/spending-history

**Purpose:** Monthly spending totals for the trend chart.

**Query parameters:**

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `months` | integer | No | 12 | Number of months of history. Min: 3, Max: 24. |

**Response (200):**
```json
{
  "success": true,
  "data": {
    "period_months": 12,
    "records": [
      {"month": "2023-04", "total_spend_usd": 9241.00},
      {"month": "2023-05", "total_spend_usd": 9548.32},
      "..."
    ]
  },
  "metadata": { ... }
}
```

**Validation errors:**
- `422` if `months` < 3 or > 24.

---

### GET /dashboard/service-breakdown

**Purpose:** Spend by service for the current or specified month.

**Query parameters:**

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `month` | string | No | current month | Format: `YYYY-MM` |

**Response (200):**
```json
{
  "success": true,
  "data": {
    "month": "2024-03",
    "total_spend_usd": 12847.32,
    "services": [
      {
        "service": "ec2",
        "display_name": "Amazon EC2",
        "spend_usd": 5231.44,
        "percent_of_total": 40.7,
        "change_vs_previous_month_percent": 5.2
      },
      {
        "service": "rds",
        "display_name": "Amazon RDS",
        "spend_usd": 2814.00,
        "percent_of_total": 21.9,
        "change_vs_previous_month_percent": 2.1
      }
    ]
  },
  "metadata": { ... }
}
```

---

## 4. Optimizer Endpoints

### GET /optimizer/findings

**Purpose:** Return all identified findings: idle resources, underutilized resources, and cost spikes.

**Query parameters:**

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `finding_type` | string | No | all | `"idle"` \| `"underutilized"` \| `"spike"` \| `"all"` |
| `min_savings_usd` | float | No | 10.0 | Only return findings with savings >= this amount |
| `sort_by` | string | No | `"savings"` | `"savings"` \| `"severity"` |

**Response (200):**
```json
{
  "success": true,
  "data": {
    "finding_count": 9,
    "total_estimated_savings_usd": 1420.00,
    "findings": [
      {
        "finding_id": "find_001",
        "finding_type": "idle",
        "severity": "high",
        "resource_id": "res_ec2_f3a9b1c2",
        "resource_name": "web-server-prod-01",
        "service": "ec2",
        "resource_type": "t3.medium",
        "region": "us-east-1",
        "evidence": {
          "avg_cpu_14d_percent": 0.3,
          "avg_network_in_14d_mbps": 0.12,
          "avg_network_out_14d_mbps": 0.04,
          "lookback_days": 14
        },
        "estimated_monthly_waste_usd": 32.11,
        "estimated_annual_waste_usd": 385.32,
        "detected_at": "2024-03-15T10:00:00Z"
      }
    ]
  },
  "metadata": { ... }
}
```

**Error responses:**
- `422` if `finding_type` is not a valid value.
- `422` if `min_savings_usd` < 0.

---

### GET /optimizer/recommendations

**Purpose:** Return prioritized recommendations derived from findings.

**Query parameters:**

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `limit` | integer | No | 20 | Maximum recommendations to return. Max: 50. |
| `severity` | string | No | all | `"high"` \| `"medium"` \| `"low"` \| `"all"` |

**Response (200):**
```json
{
  "success": true,
  "data": {
    "recommendation_count": 9,
    "total_estimated_savings_usd": 1420.00,
    "recommendations": [
      {
        "recommendation_id": "rec_001",
        "title": "Terminate idle EC2 instance: web-server-prod-01",
        "description": "This t3.medium EC2 instance has had average CPU utilization of 0.3% over the past 14 days with negligible network activity. It appears to have no active workload.",
        "finding_id": "find_001",
        "finding_type": "idle",
        "severity": "high",
        "priority_score": 92,
        "resource_id": "res_ec2_f3a9b1c2",
        "service": "ec2",
        "estimated_monthly_savings_usd": 32.11,
        "estimated_annual_savings_usd": 385.32,
        "evidence": {
          "avg_cpu_14d_percent": 0.3,
          "threshold_used_percent": 1.0,
          "lookback_days": 14
        },
        "action_steps": [
          "Verify the instance has no scheduled tasks or cron jobs.",
          "Check CloudWatch logs for any recent activity.",
          "Create an AMI snapshot before terminating.",
          "Terminate the instance via the EC2 console or CLI: aws ec2 terminate-instances --instance-ids <id>"
        ],
        "calculation_basis": "monthly_waste = resource.monthly_cost_estimate (from billing records). Priority = severity_weight(high=3) × normalized_savings_score.",
        "caveat": "Verify no production traffic depends on this instance before terminating."
      }
    ]
  },
  "metadata": { ... }
}
```

---

### GET /optimizer/resources

**Purpose:** Return all resources with their utilization classification.

**Query parameters:**

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `service` | string | No | all | Filter by service code |
| `state` | string | No | all | `"idle"` \| `"underutilized"` \| `"healthy"` \| `"all"` |
| `region` | string | No | all | Filter by AWS region |

**Response (200):**
```json
{
  "success": true,
  "data": {
    "resource_count": 20,
    "resources": [
      {
        "resource_id": "res_ec2_f3a9b1c2",
        "resource_name": "web-server-prod-01",
        "service": "ec2",
        "resource_type": "t3.medium",
        "region": "us-east-1",
        "state": "running",
        "utilization_status": "idle",
        "monthly_cost_usd": 32.11,
        "latest_metrics": {
          "date": "2024-03-15",
          "cpu_utilization_percent": 0.3,
          "memory_utilization_percent": 12.1,
          "network_in_mbps": 0.12
        }
      }
    ]
  },
  "metadata": { ... }
}
```

---

## 5. Anomaly Endpoints

### GET /anomalies

**Purpose:** Return detected cost anomalies.

**Query parameters:**

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `service` | string | No | all | Filter by service code |
| `start_date` | string | No | 90 days ago | ISO 8601 date |
| `end_date` | string | No | today | ISO 8601 date |
| `min_score` | float | No | 0.6 | Minimum anomaly score (0–1) |

**Response (200):**
```json
{
  "success": true,
  "data": {
    "anomaly_count": 3,
    "anomalies": [
      {
        "anomaly_id": "anom_001",
        "service": "ec2",
        "date": "2024-01-17",
        "expected_spend_usd": 158.32,
        "actual_spend_usd": 731.44,
        "deviation_usd": 573.12,
        "anomaly_score": 0.87,
        "detection_method": "isolation_forest",
        "severity": "high",
        "features_used": {
          "day_of_month": 17,
          "rolling_7d_mean_usd": 162.44,
          "rolling_7d_std_usd": 18.21,
          "z_score": 4.17
        },
        "possible_causes": [
          "Data transfer spike",
          "Autoscaling event",
          "Unintended resource provisioning"
        ]
      }
    ]
  },
  "metadata": { ... }
}
```

---

## 6. Forecast Endpoints

### GET /forecasts/spending

**Purpose:** Return a cost forecast for a specified horizon.

**Query parameters:**

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `horizon_days` | integer | No | 90 | Forecast horizon. Min: 7, Max: 365. |
| `service` | string | No | all | Forecast for specific service or total |
| `include_history_days` | integer | No | 90 | Historical data points to include in response |

**Response (200):**
```json
{
  "success": true,
  "data": {
    "method": "prophet",
    "horizon_days": 90,
    "service": "all",
    "evaluation_metrics": {
      "mae_usd": 42.31,
      "rmse_usd": 61.82,
      "mape_percent": 3.4,
      "holdout_days": 30
    },
    "historical": [
      {"date": "2024-01-15", "actual_spend_usd": 421.32}
    ],
    "forecast": [
      {
        "date": "2024-04-15",
        "predicted_spend_usd": 448.21,
        "lower_bound_usd": 401.14,
        "upper_bound_usd": 495.28
      }
    ],
    "trend_direction": "increasing",
    "trend_monthly_growth_percent": 1.5,
    "limitations": [
      "Forecast based on synthetic data only.",
      "Does not account for planned infrastructure changes.",
      "Prediction intervals widen beyond 60 days."
    ]
  },
  "metadata": { ... }
}
```

**Error responses:**
- `422` if `horizon_days` < 7 or > 365.
- `422` with code `INSUFFICIENT_DATA` if fewer than 90 historical records exist.

---

## 7. Estimator Endpoints

### POST /estimator/compare

**Purpose:** Accept workload parameters and return a cost comparison between two architectures.

**Request body:**
```json
{
  "scenario_name": "API Migration Analysis",
  "workload": {
    "monthly_requests": 10000000,
    "avg_request_duration_ms": 200,
    "avg_payload_size_kb": 5,
    "peak_concurrency": 500,
    "data_transfer_out_gb_month": 50
  },
  "lambda_params": {
    "memory_mb": 512,
    "include_api_gateway": true,
    "region": "us-east-1"
  },
  "ec2_params": {
    "instance_type": "t3.medium",
    "instance_count": 2,
    "hours_per_day": 24,
    "pricing_model": "on_demand",
    "storage_gb": 100,
    "include_load_balancer": true,
    "region": "us-east-1"
  },
  "migration_params": {
    "estimated_migration_days": 30,
    "developer_day_rate_usd": 500,
    "infrastructure_setup_cost_usd": 1000
  }
}
```

**Request validation:**
- `monthly_requests` must be > 0 and <= 10,000,000,000.
- `avg_request_duration_ms` must be 1–900,000.
- `memory_mb` must be one of the valid Lambda memory options.
- `instance_type` must exist in the EC2 pricing catalog.
- `pricing_model` must be one of `"on_demand"`, `"reserved_1yr"`, `"reserved_3yr"`, `"spot"`.
- `hours_per_day` must be 1–24.
- `instance_count` must be 1–1000.

**Response (200):**
```json
{
  "success": true,
  "data": {
    "scenario_id": "uuid",
    "scenario_name": "API Migration Analysis",
    "pricing_catalog_version": "1.0.0",
    "disclaimer": "These estimates are illustrative only and are not guaranteed AWS quotations. Actual costs depend on usage patterns, reserved capacity commitments, and applicable discounts.",
    "options": {
      "lambda": {
        "architecture": "lambda",
        "display_name": "AWS Lambda",
        "monthly_cost_usd": 418.00,
        "annual_cost_usd": 5016.00,
        "cost_breakdown": {
          "compute_gb_seconds_cost_usd": 334.00,
          "request_charge_usd": 2.00,
          "api_gateway_cost_usd": 82.00
        },
        "formulas_applied": {
          "compute_cost": "GB-seconds = (requests × duration_s × memory_gb). Cost = GB-seconds × $0.0000166667",
          "request_cost": "requests / 1,000,000 × $0.20 (after free tier)",
          "api_gateway": "$3.50 per million requests"
        },
        "assumptions": [
          "Free tier not applied (assume production account with existing usage)",
          "No provisioned concurrency",
          "us-east-1 pricing applied"
        ]
      },
      "ec2": {
        "architecture": "ec2",
        "display_name": "Amazon EC2",
        "monthly_cost_usd": 183.56,
        "annual_cost_usd": 2202.72,
        "cost_breakdown": {
          "compute_cost_usd": 61.56,
          "storage_cost_usd": 16.00,
          "data_transfer_cost_usd": 4.50,
          "load_balancer_cost_usd": 16.56,
          "support_cost_usd": 0
        },
        "formulas_applied": {
          "compute": "instances × hours_per_day × 30 × on_demand_hourly_rate",
          "storage": "storage_gb × $0.08 per GB-month",
          "data_transfer": "data_transfer_out_gb × $0.09"
        },
        "assumptions": [
          "On-demand pricing applied",
          "2× t3.medium instances running 24/7",
          "100 GB gp3 EBS per instance",
          "us-east-1 pricing"
        ]
      }
    },
    "comparison": {
      "cheaper_option": "ec2",
      "monthly_difference_usd": 234.44,
      "annual_difference_usd": 2813.28,
      "percent_difference": 56.1,
      "migration_cost_usd": 16000.00,
      "setup_cost_usd": 1000.00,
      "total_transition_cost_usd": 17000.00,
      "break_even_months": 72.5,
      "break_even_calculation": "total_transition_cost / monthly_savings = 17000 / 234.44 = 72.5 months",
      "recommendation_note": "Lambda is cheaper at this request volume due to its per-invocation pricing. EC2 becomes economical only at sustained high throughput."
    },
    "limitations": [
      "Lambda cold-start latency not modelled.",
      "EC2 auto-scaling costs not included.",
      "Reserved Instance pricing requires upfront commitment.",
      "Data transfer costs between services not included.",
      "Spot pricing is variable — the 70% discount is illustrative."
    ]
  },
  "metadata": { ... }
}
```

**Error responses:**
- `422` on validation failure with field-level errors.
- `503` with code `PRICING_UNAVAILABLE` if pricing catalog cannot be loaded.

---

### GET /estimator/pricing-catalog

**Purpose:** Return the current pricing catalog versions and service coverage.

**Response (200):**
```json
{
  "success": true,
  "data": {
    "catalogs": [
      {
        "service": "lambda",
        "version": "1.0.0",
        "effective_date": "2024-01-01",
        "disclaimer": "Illustrative pricing only."
      },
      {
        "service": "ec2",
        "version": "1.0.0",
        "effective_date": "2024-01-01",
        "disclaimer": "Illustrative pricing only."
      }
    ]
  },
  "metadata": { ... }
}
```

---

### GET /estimator/architectures

**Purpose:** List the architecture types supported by the estimator.

**Response (200):**
```json
{
  "success": true,
  "data": {
    "architectures": [
      {
        "id": "lambda",
        "display_name": "AWS Lambda",
        "description": "Serverless function compute",
        "required_params": ["memory_mb"],
        "optional_params": ["include_api_gateway", "region"]
      },
      {
        "id": "ec2",
        "display_name": "Amazon EC2",
        "description": "Virtual machine compute",
        "required_params": ["instance_type", "instance_count"],
        "optional_params": ["pricing_model", "storage_gb", "include_load_balancer", "region"]
      }
    ]
  },
  "metadata": { ... }
}
```

---

## 8. HTTP Status Code Summary

| Code | Meaning | Usage |
|---|---|---|
| 200 | OK | Successful GET or POST with results |
| 422 | Unprocessable Entity | Validation failure (Pydantic) |
| 404 | Not Found | Entity not found |
| 503 | Service Unavailable | Data source or pricing catalog unavailable |
| 500 | Internal Server Error | Unexpected error |

---

## 9. API Versioning

All endpoints are prefixed with `/api/v1/`. When breaking changes are needed, a `/api/v2/`
prefix will be introduced while maintaining `/api/v1/` for a deprecation period.
