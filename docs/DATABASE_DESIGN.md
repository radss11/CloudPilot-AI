# DATABASE_DESIGN.md — CloudPilot AI Data Design

**Version:** 2.1 (updated for T1.3 completion)
**Storage:** Static JSON files in `backend/data/datasets/` and `backend/data/pricing/`

---

## Synthetic Dataset (T1.3 — COMPLETE)

Small, deterministic, hand-crafted JSON files. One demo account, 7 resources,
90 days of daily billing, and daily utilization for 5 compute resources.

```
backend/data/datasets/
├── account.json          # 1 account record
├── resources.json        # 7 resource records
├── billing.json          # 630 daily cost records (7 resources × 90 days)
├── utilization.json      # 450 daily CPU/network records (5 compute resources × 90 days)
└── README.md
```

**Date range:** 2024-07-01 to 2024-09-28 (90 days)

### account.json

```json
{
  "account_id": "acc_demo_001",
  "account_name": "CloudPilot Demo Account",
  "provider": "aws",
  "region": "ap-south-1",
  "is_synthetic": true
}
```

### resources.json — 7 resources

| ID | Name | Service | Type | Monthly Cost |
|---|---|---|---|---|
| `res_ec2_web_prod` | web-server-prod | EC2 | t3.medium | $33.41 |
| `res_ec2_web_staging` | web-server-staging | EC2 | t3.medium | $33.41 |
| `res_rds_main` | mysql-main | RDS | db.t3.medium | $56.52 |
| `res_s3_assets` | app-assets-bucket | S3 | Standard | $18.00 |
| `res_s3_logs` | app-logs-bucket | S3 | Standard-IA | $4.14 |
| `res_lambda_processor` | order-processor | Lambda | 512MB | $8.72 |
| `res_rds_analytics` | mysql-analytics | RDS | db.t3.micro | $14.11 |

Each record fields: `resource_id`, `account_id`, `name`, `service`, `type`, `region`,
`monthly_cost_usd`, `notes`, `is_synthetic`.

### billing.json — 630 records

One record per resource per day. Fields: `billing_id`, `account_id`, `resource_id`,
`service`, `date`, `amount_usd`, `is_synthetic`.

Cost formula:
```
base_daily = monthly_cost_usd / 30
growth     = 1.0 + (days_elapsed / 30) × 0.015   ← 1.5% monthly growth
amount_usd = base_daily × growth × spike_multiplier
```

Spike multiplier: EC2 prod on 2024-08-19, 2024-08-20, 2024-08-21 → ×4 (incident sim).

### utilization.json — 450 records

One record per compute resource per day. Fields: `util_id`, `account_id`, `resource_id`,
`service`, `date`, `is_synthetic`, and optionally `cpu_percent`, `network_in_mbps`.

CPU uses a deterministic sine-wave oscillation around the mean (no randomness):

| Resource | Mean CPU | Range | Purpose |
|---|---|---|---|
| `res_ec2_web_prod` | 45% | 35–55% | Normal — not flagged |
| `res_ec2_web_staging` | 6% | 4–8% | **Underutilized** — triggers finding |
| `res_rds_main` | 38% | 30–46% | Normal |
| `res_rds_analytics` | 22% | 16–28% | Borderline — near threshold |
| `res_lambda_processor` | — | — | No CPU metric for Lambda |
| `res_s3_assets` | — | — | No CPU metric for S3 |
| `res_s3_logs` | — | — | No CPU metric for S3 |

---

## Pricing Catalog (T1.2 — COMPLETE)

```
backend/data/pricing/
├── ec2_pricing.json      # 5 instance types
├── lambda_pricing.json   # 4 memory configs
├── s3_pricing.json       # 6 storage classes
├── rds_pricing.json      # 3 instance configs
└── README.md
```

All files: region `ap-south-1`, currency USD, illustrative demo values only.
See `backend/data/pricing/README.md` for full pricing tables.

---

## Data Loader (T1.3 — COMPLETE)

`backend/data/loader.py` provides simple functions:

```python
from data.loader import load_account, load_resources, load_billing, load_utilization
from data.loader import load_pricing, load_dataset

account     = load_account()       # dict
resources   = load_resources()     # list[dict]
billing     = load_billing()       # list[dict]
utilization = load_utilization()   # list[dict]
ec2_pricing = load_pricing("ec2_pricing.json")  # dict
```

Paths are resolved relative to `loader.py` itself — works from any working directory.
Missing files raise `FileNotFoundError`. Malformed JSON raises `ValueError`.
