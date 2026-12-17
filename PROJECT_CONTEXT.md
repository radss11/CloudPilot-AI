# PROJECT_CONTEXT.md — CloudPilot AI

## What This Project Is

CloudPilot AI is a cloud cost optimization and infrastructure cost estimation platform.
It analyzes a small synthetic cloud spending dataset, identifies cost inefficiencies,
and helps compare infrastructure alternatives by estimated cost.

This is a portfolio project demonstrating FinOps concepts, full-stack development, and
basic data analysis — built to be understandable and explainable in a technical interview.

---

## Two Products

### Product A — Cloud Cost Optimizer

- Display spending trends and service-wise costs.
- Identify basic cost inefficiencies (high spend, potential waste).
- Detect unusual spending increases.
- Show simple optimization recommendations with estimated savings.

### Product B — Infrastructure Cost Estimator

- Accept user workload inputs.
- Compare infrastructure options (AWS Lambda vs EC2) by estimated cost.
- Show monthly and annual cost estimates.
- Display assumptions, cost differences, and a basic break-even calculation.

---

## Development Stage

**Current phase:** Phase 3 — Infrastructure Cost Estimator COMPLETE (Phase 4 deferred; Phase 5 next).
**Completed:** backend scaffold, pricing catalogs, synthetic dataset + loader, frontend
scaffold, the full Cloud Cost Optimizer (backend + dashboard UI), and the full
Infrastructure Cost Estimator (backend + interactive estimator/comparison UI).
**Data:** Synthetic only. No real AWS account required.

---

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React 18 + Vite + TypeScript |
| Styling | Tailwind CSS |
| Charts | Recharts |
| Backend | FastAPI + Python 3.11 |
| Config | pydantic-settings |
| Data | Small static JSON files |
| ML (later) | One anomaly detection method + one forecasting method (if justified) |
| Testing | pytest + Vitest + React Testing Library |
| Deployment | Local first; Docker can be added later |

---

## Key Constraints

- No paid AWS account required.
- No live pricing API. All pricing values are illustrative demo values.
- Synthetic dataset: one account, 5–10 resources, modest spending history.
- Run locally without Docker for development.
- Keep the code beginner-friendly and interview-explainable.

---

## Pricing Catalog Scope

Covers four services, `ap-south-1` region, USD currency, illustrative prices only:

- **EC2:** 5 representative instance types.
- **Lambda:** 3–4 representative memory configurations.
- **S3:** 6 storage classes (Standard, Intelligent-Tiering, Standard-IA, Glacier Instant, Glacier Flexible, Glacier Deep Archive).
- **RDS:** 3 representative instance configurations.

---

## What This Project Is Not

- Not connected to a real AWS account.
- Not a replacement for AWS Cost Explorer.
- Pricing estimates are illustrative only — not official AWS quotations.
- Not a production billing system.
