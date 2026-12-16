# PROJECT_CONTEXT.md — CloudPilot AI

## What This Project Is

CloudPilot AI is a cloud cost optimization and infrastructure estimation platform.
It analyzes cloud spending, identifies cost inefficiencies, forecasts expenditure, and
compares infrastructure alternatives to help businesses make cost-effective cloud decisions.

This is a portfolio-grade project demonstrating FinOps engineering, ML integration, and
full-stack development with a professional UI.

---

## Two Products in One Application

### Product A — Cloud Cost Optimizer

Gives organizations visibility into their cloud spending and surfaces actionable
recommendations to reduce waste.

Core capabilities:
- Dashboard with total spend, service-wise breakdown, and monthly trend.
- Identification of idle resources (zero or near-zero utilization).
- Identification of underutilized resources (utilization below configured threshold).
- Detection of cost anomalies (unusual spend spikes).
- Forecasting of future cloud expenditure.
- Prioritized optimization recommendations with estimated savings and supporting evidence.

### Product B — Cloud Infrastructure Cost Estimator

Allows users to compare alternative infrastructure approaches and understand the cost
implications before committing to an architecture.

Core capabilities:
- Accept user-supplied workload assumptions.
- Estimate monthly and annual costs for each architecture option.
- Initially supports: AWS Lambda vs Amazon EC2.
- Accounts for supporting infrastructure, migration costs, and setup costs.
- Calculates cost difference, potential savings, and break-even period.
- Displays all assumptions, formulas, and limitations clearly.
- Designed to add new architecture types without a rewrite.

---

## Who Uses This

- Developers and architects evaluating infrastructure options.
- FinOps practitioners reviewing cloud spending.
- Engineering managers seeking cost visibility.
- Portfolio reviewers and technical interviewers assessing the builder's skills.

---

## Development Stage

**Current phase:** Phase 0 — Architecture and project specification.
**Application code:** Not yet written.
**Data:** Synthetic only. No real AWS account required.

---

## Key Constraints

| Constraint | Rationale |
|---|---|
| No paid AWS account required | Portfolio accessibility |
| Synthetic data for all features | Offline demo capability |
| No paid external APIs | Zero-cost operation |
| Docker deployment | Reproducible environment |
| Transparent calculations | FinOps credibility |
| No hardcoded pricing | Maintainability |
| Configurable thresholds | Avoids magic numbers |

---

## Technology Summary

| Layer | Technology |
|---|---|
| Frontend framework | React 18 + Vite |
| Frontend language | TypeScript (strict) |
| Styling | Tailwind CSS |
| Charts | Recharts |
| Backend framework | FastAPI |
| Backend language | Python 3.11+ |
| Data processing | Pandas, NumPy |
| ML — Forecasting | Prophet |
| ML — Anomaly detection | Scikit-learn (Isolation Forest) |
| Data format (initial) | Synthetic JSON |
| Containerization | Docker + Docker Compose |
| Testing — Backend | Pytest |
| Testing — Frontend | Vitest + React Testing Library |

Full rationale for each choice is in `DECISIONS.md`.

---

## Repository Layout (Top Level)

```
cloudsense_ai/
├── backend/          # FastAPI application
├── frontend/         # React + Vite application
├── docs/             # All project documentation
├── AGENTS.md         # Agent operating instructions
├── ARCHITECTURE.md   # Technical architecture
├── DECISIONS.md      # Architecture decision records
├── TASKS.md          # Implementation task list
├── DEVELOPMENT_LOG.md
├── PROJECT_CONTEXT.md (this file)
└── README.md
```

Full structure is in `ARCHITECTURE.md`.

---

## Important Terminology

| Term | Meaning in this project |
|---|---|
| Resource | An individual cloud infrastructure item (EC2 instance, Lambda function, S3 bucket, etc.) |
| Finding | A detected issue: idle resource, underutilization, anomaly |
| Recommendation | An actionable suggestion derived from one or more findings |
| Scenario | A named infrastructure comparison in the Estimator |
| Pricing catalog | The structured pricing data files in `backend/data/pricing/` |
| Synthetic data | Programmatically generated data that mimics real cloud billing patterns |
| Data source label | `"data_source": "synthetic"` or `"data_source": "aws_live"` on every API response |

---

## What This Project Is Not

- Not a real AWS cost management tool connected to live accounts.
- Not a replacement for AWS Cost Explorer or CloudHealth.
- Not a production billing system.
- Not a security or compliance scanner.
- Pricing estimates are illustrative, not guaranteed AWS quotations.
