# REQUIREMENTS.md — CloudPilot AI

**Version:** 1.0.0
**Status:** Baseline — approved for implementation.

---

## 1. Functional Requirements

### FR-01: Dashboard Overview

| ID | Requirement |
|---|---|
| FR-01-01 | The system shall display total cloud spend for the current and previous month. |
| FR-01-02 | The system shall display a month-over-month spend change as an amount and percentage. |
| FR-01-03 | The system shall display a service-wise cost breakdown as a horizontal bar chart. |
| FR-01-04 | The system shall display a 12-month historical spend trend as a line or area chart. |
| FR-01-05 | The system shall display the count of idle resources, underutilized resources, and cost anomalies. |
| FR-01-06 | The system shall display the total estimated monthly savings from all findings. |
| FR-01-07 | Every dashboard view shall prominently display a synthetic data badge. |

### FR-02: Resource Analysis

| ID | Requirement |
|---|---|
| FR-02-01 | The system shall identify idle resources based on configurable CPU and network thresholds. |
| FR-02-02 | The system shall identify underutilized resources based on a configurable CPU threshold. |
| FR-02-03 | Each finding shall include the resource ID, resource type, region, and triggering metric values. |
| FR-02-04 | Each finding shall include the estimated monthly cost of the waste. |
| FR-02-05 | The lookback period for each detection type shall be configurable. |

### FR-03: Cost Anomaly Detection

| ID | Requirement |
|---|---|
| FR-03-01 | The system shall detect unusual cost increases per service using historical baseline comparison. |
| FR-03-02 | Each detected anomaly shall include the date, service, expected cost, actual cost, and deviation. |
| FR-03-03 | Anomaly detection shall use Isolation Forest on feature-engineered billing data. |
| FR-03-04 | The anomaly score threshold shall be configurable. |
| FR-03-05 | The system shall not raise false positives on normal month-end billing patterns embedded in synthetic data. |

### FR-04: Cost Forecasting

| ID | Requirement |
|---|---|
| FR-04-01 | The system shall forecast total daily cloud spend for a configurable horizon (default 90 days). |
| FR-04-02 | Forecasts shall include upper and lower prediction intervals. |
| FR-04-03 | The forecast method used shall be recorded in every response (Prophet or linear_fallback). |
| FR-04-04 | When fewer than 90 days of daily history are available, the system shall fall back to linear projection. |
| FR-04-05 | Forecast evaluation metrics (MAE, RMSE, MAPE) shall be computable on a held-out period. |

### FR-05: Recommendations

| ID | Requirement |
|---|---|
| FR-05-01 | The system shall generate a recommendation for each finding. |
| FR-05-02 | Each recommendation shall include a title, description, evidence, estimated savings, and priority. |
| FR-05-03 | Each recommendation shall include step-by-step action guidance. |
| FR-05-04 | Recommendations shall be sorted by priority score (severity × savings). |
| FR-05-05 | The formula or rule that produced each recommendation shall be included in the response. |
| FR-05-06 | Recommendations with estimated savings below the configured minimum shall be omitted. |

### FR-06: Infrastructure Cost Estimator

| ID | Requirement |
|---|---|
| FR-06-01 | The system shall accept workload assumptions from the user via a form. |
| FR-06-02 | The system shall estimate monthly and annual costs for AWS Lambda. |
| FR-06-03 | The system shall estimate monthly and annual costs for Amazon EC2. |
| FR-06-04 | Lambda cost estimation shall account for: request volume, execution duration, allocated memory, request charges, and compute charges. |
| FR-06-05 | EC2 cost estimation shall account for: instance type, instance count, operating hours, pricing model, storage (EBS), and data transfer. |
| FR-06-06 | Each estimate shall include supporting infrastructure costs (API Gateway for Lambda; ELB and monitoring for EC2). |
| FR-06-07 | The system shall calculate migration and setup cost estimates. |
| FR-06-08 | The system shall calculate cost difference, potential savings, and break-even period. |
| FR-06-09 | Every estimate shall display all assumptions, the formulas applied, and the limitations. |
| FR-06-10 | Every estimate shall display the pricing catalog version used. |
| FR-06-11 | Every estimate shall include a disclaimer that prices are illustrative, not guaranteed AWS quotations. |
| FR-06-12 | The estimator architecture shall support adding new infrastructure types without modifying existing estimators. |

---

## 2. Non-Functional Requirements

### NFR-01: Correctness

| ID | Requirement |
|---|---|
| NFR-01-01 | All financial calculations must be reproducible from the documented formulas. |
| NFR-01-02 | Synthetic data must produce meaningful, non-trivial findings. |
| NFR-01-03 | The same synthetic seed must always produce the same data and therefore the same findings. |

### NFR-02: Usability

| ID | Requirement |
|---|---|
| NFR-02-01 | The application shall load the overview page within 3 seconds on a local network. |
| NFR-02-02 | All charts shall be readable at 1280×800 resolution. |
| NFR-02-03 | The estimator form shall validate inputs inline and show errors before submission. |
| NFR-02-04 | Loading states shall be displayed for all async API calls. |
| NFR-02-05 | Error states shall provide a user-friendly message and a retry option. |

### NFR-03: Maintainability

| ID | Requirement |
|---|---|
| NFR-03-01 | No pricing values shall be hardcoded in engine or service code. |
| NFR-03-02 | No analysis thresholds shall be hardcoded in engine or service code. |
| NFR-03-03 | Adding a new infrastructure estimator type shall require creating one new file and one registry entry. |
| NFR-03-04 | Backend unit test coverage for business logic modules shall be at least 80%. |

### NFR-04: Portability

| ID | Requirement |
|---|---|
| NFR-04-01 | The application shall run with `docker-compose up` without additional configuration. |
| NFR-04-02 | The application shall not require any paid cloud services. |
| NFR-04-03 | The application shall not require an internet connection after Docker images are built. |

### NFR-05: Security

| ID | Requirement |
|---|---|
| NFR-05-01 | No secrets or credentials shall be committed to the repository. |
| NFR-05-02 | All environment-specific configuration shall use `.env` files excluded from Git. |
| NFR-05-03 | CORS shall be restricted to configured origins. |
| NFR-05-04 | All API inputs shall be validated before processing. |

---

## 3. Constraints

| ID | Constraint | Category |
|---|---|---|
| CON-01 | No paid AWS account required for any core feature. | Cost |
| CON-02 | No paid external APIs. | Cost |
| CON-03 | Synthetic data only for initial release. | Data |
| CON-04 | Backend: Python 3.11+, FastAPI, Pydantic. | Technology |
| CON-05 | Frontend: TypeScript, React, Vite, Tailwind CSS, Recharts. | Technology |
| CON-06 | ML: Prophet (forecasting), Scikit-learn (anomaly detection). | Technology |
| CON-07 | Testing: Pytest, Vitest + RTL. | Technology |
| CON-08 | Deployment: Docker, Docker Compose. | Deployment |
| CON-09 | Suitable for a student portfolio. | Scope |

---

## 4. Out of Scope (v1)

- Real AWS account integration.
- Multi-cloud support (Azure, GCP).
- User authentication and authorization.
- Persistent database (SQLite, PostgreSQL).
- Real-time data streaming.
- Budget alerts and notifications.
- Role-based access control.
- Cost allocation tags and chargeback.
- Reserved Instance or Savings Plan purchasing.
- Rightsizing API calls to AWS.
- Automated remediation of findings.
