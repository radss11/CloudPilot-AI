# Synthetic Dataset — CloudPilot AI

## Overview

This directory contains a small, deterministic synthetic dataset used to demonstrate
the Cloud Cost Optimizer. All values are fictional and labelled `is_synthetic: true`.

**Date range:** 2024-07-01 to 2024-09-28 (90 days)
**Account:** `acc_demo_001` — CloudPilot Demo Account, `ap-south-1`

---

## Files

| File | Records | Description |
|---|---|---|
| `account.json` | 1 | The demo AWS account |
| `resources.json` | 7 | Cloud resources across EC2, RDS, S3, Lambda |
| `billing.json` | 630 | Daily cost per resource (7 resources × 90 days) |
| `utilization.json` | 450 | Daily CPU/network metrics (5 compute resources × 90 days) |

---

## Resources

| ID | Name | Service | Type | Monthly Cost |
|---|---|---|---|---|
| `res_ec2_web_prod` | web-server-prod | EC2 | t3.medium | $33.41 |
| `res_ec2_web_staging` | web-server-staging | EC2 | t3.medium | $33.41 |
| `res_rds_main` | mysql-main | RDS | db.t3.medium | $56.52 |
| `res_s3_assets` | app-assets-bucket | S3 | Standard | $18.00 |
| `res_s3_logs` | app-logs-bucket | S3 | Standard-IA | $4.14 |
| `res_lambda_processor` | order-processor | Lambda | 512MB | $8.72 |
| `res_rds_analytics` | mysql-analytics | RDS | db.t3.micro | $14.11 |

---

## Deliberate Patterns

These patterns are intentional so the optimizer has meaningful findings to surface:

**Underutilized resource:**
`res_ec2_web_staging` (web-server-staging) has average CPU of ~6%, ranging 4–8%.
This is below the 20% underutilization threshold, so the optimizer will flag it.
Recommendation: downsize from t3.medium to t3.small, or shut it down.

**Cost spike:**
`res_ec2_web_prod` has 3 spike days on 2024-08-19, 2024-08-20, 2024-08-21.
On those days, cost is approximately 4× the daily baseline (~$4.56 vs ~$1.14).
The spike detector will flag this as an unusual cost increase.

**Gradual cost growth:**
All resources have a 1.5% monthly cost increase built into the daily billing.
This creates a visible upward trend in the spending chart, making the forecasting
demo meaningful.

---

## Loading the Data

Use `backend/data/loader.py`:

```python
from data.loader import load_account, load_resources, load_billing, load_utilization

account = load_account()
resources = load_resources()
billing = load_billing()
utilization = load_utilization()
```

Or use the generic loader to access any file:

```python
from data.loader import load_dataset

data = load_dataset("billing.json")
```
