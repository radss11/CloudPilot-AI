# Pricing Catalog — CloudPilot AI

## Overview

This directory contains the pricing data used by the Infrastructure Cost Estimator.

**⚠ All values are illustrative demo values for portfolio use only.**
They are not official AWS prices and should not be used for real financial planning.
Verify current pricing at [aws.amazon.com/pricing](https://aws.amazon.com/pricing).

---

## Files

| File | Service | Configurations |
|---|---|---|
| `ec2_pricing.json` | Amazon EC2 | 5 instance types (t3.micro → m5.large) |
| `lambda_pricing.json` | AWS Lambda | 4 memory configs (128 MB → 2048 MB) |
| `s3_pricing.json` | Amazon S3 | 6 storage classes |
| `rds_pricing.json` | Amazon RDS (MySQL) | 3 instance classes (db.t3.micro → db.m5.large) |

---

## Common Catalog Fields

Every file shares the same envelope:

```json
{
  "catalog_id": "...",
  "version": "1.0.0",
  "effective_date": "2025-01-01",
  "region": "ap-south-1",
  "currency": "USD",
  "disclaimer": "...",
  "notes": [ "..." ]
}
```

- **Region:** `ap-south-1` (Mumbai) throughout.
- **Currency:** USD throughout.
- **Version:** Bump when prices are updated so estimates can record which catalog was used.

---

## EC2 Instance Types

| Instance | vCPU | Memory | Hourly Rate (USD) |
|---|---|---|---|
| t3.micro | 2 | 1 GB | $0.0116 |
| t3.small | 2 | 2 GB | $0.0232 |
| t3.medium | 2 | 4 GB | $0.0464 |
| t3.large | 2 | 8 GB | $0.0928 |
| m5.large | 2 | 8 GB | $0.1120 |

Additional: gp3 EBS storage at $0.0928/GB-month. Data transfer out at $0.1093/GB.

---

## Lambda Configurations

Compute charge: $0.0000166667 per GB-second.
Request charge: $0.20 per million requests.

| Memory | GB-seconds multiplier | Typical use |
|---|---|---|
| 128 MB | 0.125 | Lightweight handlers |
| 512 MB | 0.5 | Standard APIs |
| 1024 MB | 1.0 | Data processing |
| 2048 MB | 2.0 | Memory-intensive tasks |

---

## S3 Storage Classes

| Class | Storage ($/GB-month) | Retrieval ($/GB) | Min Duration |
|---|---|---|---|
| Standard | $0.025 | — | None |
| Intelligent-Tiering | $0.025 | — | None |
| Standard-IA | $0.0138 | $0.01 | 30 days |
| Glacier Instant Retrieval | $0.005 | $0.03 | 90 days |
| Glacier Flexible Retrieval | $0.0045 | $0.0147 | 90 days |
| Glacier Deep Archive | $0.002 | $0.0245 | 180 days |

Retrieval fees and minimum duration charges are described in notes but not calculated
in the estimator's initial implementation.

---

## RDS Configurations (MySQL 8.0, Single-AZ)

| Instance | vCPU | Memory | Hourly Rate (USD) |
|---|---|---|---|
| db.t3.micro | 2 | 1 GB | $0.0196 |
| db.t3.medium | 2 | 4 GB | $0.0785 |
| db.m5.large | 2 | 8 GB | $0.195 |

Additional: gp2 storage at $0.138/GB-month.

---

## Updating Prices

To update pricing:
1. Edit the relevant JSON file.
2. Bump the `version` field (e.g. `"1.0.0"` → `"1.1.0"`).
3. Update `effective_date`.
4. Run `python -m pytest backend/tests/test_pricing_catalog.py -v` to validate.
