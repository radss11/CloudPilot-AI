# REQUIREMENTS.md — CloudPilot AI

**Version:** 2.0 (simplified)

---

## Functional Requirements

### Cloud Cost Optimizer

- Display total spending and month-over-month change.
- Show service-wise cost breakdown.
- Show a spending trend over the available history.
- Flag resources that appear underutilized or wasteful based on simple thresholds.
- Detect unusual spending increases (spikes).
- Show optimization recommendations with estimated savings.
- Label all data as synthetic.

### Infrastructure Cost Estimator

- Accept user workload inputs via a form.
- Estimate monthly and annual costs for AWS Lambda and Amazon EC2.
- Show line-item cost breakdown per option.
- Display all assumptions used in the calculation.
- Show cost difference and estimated break-even period.
- Include a disclaimer that all prices are illustrative demo values.
- Display the pricing catalog version used.

---

## Non-Functional Requirements

- Runs locally without Docker or any paid cloud service.
- No live AWS pricing API — all prices are static illustrative values.
- Synthetic data: one account, 5–10 resources, modest spending history.
- Pricing catalog covers: EC2 (5 types), Lambda (3–4 configs), S3 (6 storage classes), RDS (3 configs).
- Region: `ap-south-1`. Currency: USD.
- Backend test coverage: aim for meaningful tests on business logic; avoid testing trivial getters.
- Code is readable and explainable to a beginner.

---

## Out of Scope

- Real AWS account integration.
- Multi-cloud (Azure, GCP).
- User authentication.
- Persistent database.
- Budget alerts.
- Automated remediation.
- LLM or AI agent integration.
- Production-grade scaling, rate limiting, or multi-tenancy.
