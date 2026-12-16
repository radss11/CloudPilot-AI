# ARCHITECTURE.md — CloudPilot AI Technical Architecture

**Version:** 1.0.0
**Phase:** 0 — Architecture and Project Specification
**Status:** Authoritative. Do not modify without explicit instruction.

---

## 1. System Overview

CloudPilot AI is a full-stack web application with two separable but integrated products:

- **Product A — Cloud Cost Optimizer:** Analyzes historical cloud spending and surfaces
  findings and recommendations.
- **Product B — Cloud Infrastructure Cost Estimator:** Accepts workload parameters and
  compares architecture alternatives by estimated cost.

Both products share a single FastAPI backend and a single React frontend.
The backend is a modular monolith — logically separated by domain, deployed as one process.

```
┌─────────────────────────────────────────────────────────────────┐
│                        React Frontend                           │
│          (TypeScript, Vite, Tailwind CSS, Recharts)             │
│   Overview Page │ Optimization Page │ Estimator Page            │
└────────────────────────┬────────────────────────────────────────┘
                         │  HTTP REST (JSON)
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                     FastAPI Backend                             │
│  ┌──────────┐  ┌──────────┐  ┌───────────┐  ┌──────────────┐  │
│  │  Router  │  │  Router  │  │  Router   │  │   Router     │  │
│  │Dashboard │  │Optimizer │  │Estimator  │  │  ML / Health │  │
│  └────┬─────┘  └────┬─────┘  └─────┬─────┘  └──────┬───────┘  │
│       │             │              │                │          │
│  ┌────▼─────────────▼──────────────▼────────────────▼───────┐  │
│  │                    Service Layer                          │  │
│  │  CostAnalysisService │ ResourceAnalysisService            │  │
│  │  WasteDetectionService │ RecommendationService            │  │
│  │  EstimatorService │ AnomalyService │ ForecastService      │  │
│  └───────────────────────────┬───────────────────────────────┘  │
│                              │                                  │
│  ┌───────────────────────────▼───────────────────────────────┐  │
│  │                   Engine Layer                            │  │
│  │  CostAggregationEngine │ IdleResourceEngine               │  │
│  │  UnderutilizationEngine │ SpikeDetectionEngine            │  │
│  │  SavingsCalculator │ PricingEngine                        │  │
│  │  AnomalyDetectionEngine │ ForecastingEngine               │  │
│  └───────────────────────────┬───────────────────────────────┘  │
│                              │                                  │
│  ┌───────────────────────────▼───────────────────────────────┐  │
│  │                Data Access Layer                          │  │
│  │  Repositories (abstract base + concrete JSON impl)        │  │
│  │  DataNormalizer │ SyntheticDataGenerator                  │  │
│  └───────────────────────────┬───────────────────────────────┘  │
│                              │                                  │
│  ┌───────────────────────────▼───────────────────────────────┐  │
│  │              Data / ML Artifacts                          │  │
│  │  backend/data/datasets/*.json                             │  │
│  │  backend/data/pricing/*.json                              │  │
│  │  backend/ml/models/*.pkl                                  │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Complete Repository Structure

```
cloudsense_ai/
│
├── AGENTS.md                        # Agent operating instructions (read first)
├── ARCHITECTURE.md                  # This file
├── DECISIONS.md                     # Architecture decision records
├── TASKS.md                         # Phase-by-phase task list
├── DEVELOPMENT_LOG.md               # Running log of work done
├── PROJECT_CONTEXT.md               # Project identity and context
├── README.md                        # Public-facing project README
│
├── docs/
│   ├── REQUIREMENTS.md              # Functional and non-functional requirements
│   ├── SYSTEM_DESIGN.md             # Detailed system design narrative
│   ├── DATABASE_DESIGN.md           # Data models and synthetic dataset design
│   ├── API_DOCUMENTATION.md         # Complete REST API specification
│   ├── DEVELOPMENT_ROADMAP.md       # Phase and task planning
│   ├── TESTING_STRATEGY.md          # Testing approach and coverage targets
│   ├── DEPLOYMENT.md                # Docker and deployment instructions
│   └── handoffs/
│       └── LATEST_HANDOFF.md        # Current state for the next agent
│
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   ├── .env.example
│   ├── pyproject.toml               # Project metadata and tool config (ruff, pytest)
│   │
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                  # FastAPI app factory, middleware, router registration
│   │   │
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── v1/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── router.py        # Aggregates all v1 routers
│   │   │   │   ├── dashboard.py     # GET /api/v1/dashboard/*
│   │   │   │   ├── optimizer.py     # GET /api/v1/optimizer/*
│   │   │   │   ├── estimator.py     # POST /api/v1/estimator/*
│   │   │   │   ├── anomalies.py     # GET /api/v1/anomalies/*
│   │   │   │   ├── forecasts.py     # GET /api/v1/forecasts/*
│   │   │   │   └── health.py        # GET /api/v1/health
│   │   │
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── common.py            # Shared response envelopes, pagination, errors
│   │   │   ├── dashboard.py         # Dashboard request/response schemas
│   │   │   ├── optimizer.py         # Optimizer request/response schemas
│   │   │   ├── estimator.py         # Estimator request/response schemas
│   │   │   ├── anomaly.py           # Anomaly schemas
│   │   │   ├── forecast.py          # Forecast schemas
│   │   │   └── resource.py          # Resource and finding schemas
│   │   │
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── cost_analysis_service.py
│   │   │   ├── resource_analysis_service.py
│   │   │   ├── waste_detection_service.py
│   │   │   ├── recommendation_service.py
│   │   │   ├── estimator_service.py
│   │   │   ├── anomaly_service.py
│   │   │   └── forecast_service.py
│   │   │
│   │   ├── engines/
│   │   │   ├── __init__.py
│   │   │   ├── cost_aggregation.py
│   │   │   ├── idle_resource_detector.py
│   │   │   ├── underutilization_detector.py
│   │   │   ├── spike_detector.py
│   │   │   ├── savings_calculator.py
│   │   │   ├── recommendation_prioritizer.py
│   │   │   ├── pricing_engine.py
│   │   │   └── estimator/
│   │   │       ├── __init__.py
│   │   │       ├── base_estimator.py        # Abstract base class
│   │   │       ├── lambda_estimator.py
│   │   │       ├── ec2_estimator.py
│   │   │       └── comparison_engine.py
│   │   │
│   │   ├── ml/
│   │   │   ├── __init__.py
│   │   │   ├── anomaly_detection/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── detector.py              # IsolationForest wrapper
│   │   │   │   ├── feature_engineering.py   # Feature extraction for anomaly input
│   │   │   │   └── trainer.py               # Training pipeline
│   │   │   └── forecasting/
│   │   │       ├── __init__.py
│   │   │       ├── forecaster.py            # Prophet wrapper
│   │   │       ├── preprocessor.py          # Time-series preprocessing
│   │   │       └── evaluator.py             # MAE, RMSE, MAPE calculation
│   │   │
│   │   └── config/
│   │       ├── __init__.py
│   │       ├── settings.py                  # Pydantic BaseSettings from env vars
│   │       └── thresholds.py                # Configurable analysis thresholds
│   │
│   ├── data/
│   │   ├── repositories/
│   │   │   ├── __init__.py
│   │   │   ├── base.py                      # Abstract repository interfaces
│   │   │   ├── billing_repository.py
│   │   │   ├── resource_repository.py
│   │   │   ├── utilization_repository.py
│   │   │   ├── pricing_repository.py
│   │   │   └── findings_repository.py
│   │   │
│   │   ├── generators/
│   │   │   ├── __init__.py
│   │   │   ├── synthetic_generator.py       # Main orchestrator
│   │   │   ├── billing_generator.py
│   │   │   ├── resource_generator.py
│   │   │   └── utilization_generator.py
│   │   │
│   │   ├── normalizers/
│   │   │   ├── __init__.py
│   │   │   └── data_normalizer.py           # Normalize raw records to internal models
│   │   │
│   │   ├── datasets/                        # Generated JSON files (git-ignored if large)
│   │   │   ├── accounts.json
│   │   │   ├── resources.json
│   │   │   ├── billing_records.json
│   │   │   ├── utilization_metrics.json
│   │   │   └── README.md                    # Describes each dataset
│   │   │
│   │   └── pricing/
│   │       ├── lambda_pricing.json
│   │       ├── ec2_pricing.json
│   │       ├── s3_pricing.json
│   │       ├── rds_pricing.json
│   │       └── README.md                    # Pricing catalog documentation
│   │
│   ├── ml/
│   │   └── models/                          # Serialized trained models (.pkl)
│   │       └── .gitkeep
│   │
│   └── tests/
│       ├── __init__.py
│       ├── conftest.py                      # Shared fixtures
│       ├── test_cost_aggregation.py
│       ├── test_idle_resource_detector.py
│       ├── test_underutilization_detector.py
│       ├── test_spike_detector.py
│       ├── test_savings_calculator.py
│       ├── test_pricing_engine.py
│       ├── test_lambda_estimator.py
│       ├── test_ec2_estimator.py
│       ├── test_comparison_engine.py
│       ├── test_anomaly_detection.py
│       ├── test_forecasting.py
│       ├── test_synthetic_generator.py
│       ├── test_repositories.py
│       └── test_api/
│           ├── __init__.py
│           ├── test_dashboard_routes.py
│           ├── test_optimizer_routes.py
│           ├── test_estimator_routes.py
│           ├── test_anomaly_routes.py
│           └── test_forecast_routes.py
│
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   ├── tsconfig.json
│   ├── tsconfig.node.json
│   ├── vite.config.ts
│   ├── vitest.config.ts
│   ├── tailwind.config.ts
│   ├── postcss.config.js
│   ├── index.html
│   ├── .env.example
│   │
│   ├── public/
│   │   └── favicon.ico
│   │
│   └── src/
│       ├── main.tsx                         # React entry point
│       ├── App.tsx                          # Router setup
│       ├── vite-env.d.ts
│       │
│       ├── pages/
│       │   ├── Overview/
│       │   │   ├── OverviewPage.tsx
│       │   │   └── __tests__/
│       │   │       └── OverviewPage.test.tsx
│       │   ├── Optimization/
│       │   │   ├── OptimizationPage.tsx
│       │   │   └── __tests__/
│       │   │       └── OptimizationPage.test.tsx
│       │   └── Estimator/
│       │       ├── EstimatorPage.tsx
│       │       └── __tests__/
│       │           └── EstimatorPage.test.tsx
│       │
│       ├── components/
│       │   ├── layout/
│       │   │   ├── AppShell.tsx             # Sidebar + header wrapper
│       │   │   ├── Sidebar.tsx
│       │   │   ├── Header.tsx
│       │   │   └── PageContainer.tsx
│       │   │
│       │   ├── common/
│       │   │   ├── MetricCard.tsx
│       │   │   ├── SyntheticDataBadge.tsx   # Prominent "SYNTHETIC DATA" indicator
│       │   │   ├── LoadingSpinner.tsx
│       │   │   ├── ErrorBoundary.tsx
│       │   │   ├── EmptyState.tsx
│       │   │   └── Tooltip.tsx
│       │   │
│       │   ├── charts/
│       │   │   ├── MonthlySpendChart.tsx
│       │   │   ├── ServiceBreakdownChart.tsx
│       │   │   ├── ForecastChart.tsx
│       │   │   └── AnomalyChart.tsx
│       │   │
│       │   ├── optimizer/
│       │   │   ├── FindingCard.tsx
│       │   │   ├── FindingsList.tsx
│       │   │   ├── RecommendationCard.tsx
│       │   │   ├── RecommendationsList.tsx
│       │   │   └── SeverityBadge.tsx
│       │   │
│       │   └── estimator/
│       │       ├── WorkloadForm.tsx
│       │       ├── ComparisonResultCard.tsx
│       │       ├── CostBreakdownTable.tsx
│       │       ├── BreakevenChart.tsx
│       │       └── AssumptionsPanel.tsx
│       │
│       ├── hooks/
│       │   ├── useDashboard.ts
│       │   ├── useOptimizer.ts
│       │   ├── useEstimator.ts
│       │   ├── useAnomalies.ts
│       │   └── useForecasts.ts
│       │
│       ├── api/
│       │   ├── client.ts                    # Axios instance with base URL and interceptors
│       │   ├── dashboard.ts
│       │   ├── optimizer.ts
│       │   ├── estimator.ts
│       │   ├── anomalies.ts
│       │   └── forecasts.ts
│       │
│       ├── types/
│       │   ├── api.ts                       # API response types (matches backend schemas)
│       │   ├── dashboard.ts
│       │   ├── optimizer.ts
│       │   ├── estimator.ts
│       │   └── common.ts
│       │
│       ├── utils/
│       │   ├── formatCurrency.ts
│       │   ├── formatPercent.ts
│       │   ├── formatDate.ts
│       │   └── chartHelpers.ts
│       │
│       └── constants/
│           ├── routes.ts
│           └── theme.ts
│
└── docker-compose.yml
```

---

## 3. Module Responsibilities

### 3.1 Backend Modules

#### A. API Layer (`app/api/v1/`)

**Purpose:** Translate HTTP requests into service calls and HTTP responses.

**Responsibilities:**
- Parse and validate request parameters using Pydantic schemas.
- Call the appropriate service.
- Wrap service responses in the standard API envelope.
- Return appropriate HTTP status codes.
- Handle and format errors.

**What it must NOT do:** Contain business logic. No calculations, no data processing.

**Dependencies:** Service layer, Pydantic schemas.

---

#### B. Service Layer (`app/services/`)

**Purpose:** Orchestrate engine calls for a given use case.

**Responsibilities:**
- Coordinate multiple engines to fulfil a request.
- Retrieve data from repositories.
- Pass data to engines.
- Assemble the response from engine outputs.
- Apply data source labeling.

**What it must NOT do:** Contain calculation logic (delegated to engines). Do not read data files directly.

**Dependencies:** Engine layer, repository layer.

---

#### C. Cost Analysis Engine (`app/engines/cost_aggregation.py`)

**Purpose:** Aggregate and summarize billing records.

**Responsibilities:**
- Compute total spend over a date range.
- Compute spend by service.
- Compute spend by account.
- Compute month-over-month change.
- Compute spend trend series for charts.

**Inputs:** List of `BillingRecord` objects, date range.
**Outputs:** `CostSummary`, `ServiceBreakdown`, `MonthlyTrend` objects.
**Dependencies:** None (pure computation on typed data structures).

---

#### D. Resource Analysis Engine (`app/engines/idle_resource_detector.py`, `underutilization_detector.py`)

**Purpose:** Classify resources by their utilization status.

**Responsibilities:**
- Idle detection: flag resources with average CPU < `IDLE_CPU_THRESHOLD` AND average network
  < `IDLE_NETWORK_THRESHOLD` over `IDLE_LOOKBACK_DAYS`.
- Underutilization: flag resources with average CPU < `UNDERUTIL_CPU_THRESHOLD` over lookback period.
- Attach the specific utilization metrics that triggered the flag (the evidence).

**Inputs:** List of `Resource` objects with associated `UtilizationMetric` records.
**Outputs:** List of `ResourceFinding` objects with status, evidence, and estimated waste cost.
**Thresholds:** Defined in `config/thresholds.py`, not hardcoded.

---

#### E. Waste Detection Engine (`app/engines/spike_detector.py`)

**Purpose:** Identify unusual cost increases.

**Responsibilities:**
- Rolling average baseline: compute N-day rolling mean and standard deviation of daily spend per service.
- Flag days where spend exceeds `mean + (SPIKE_STDDEV_MULTIPLIER × stddev)`.
- Assign a spike score (how many standard deviations above baseline).

**Inputs:** `BillingRecord` time series per service.
**Outputs:** List of `CostAnomaly` objects with date, service, expected amount, actual amount, deviation score.

---

#### F. Recommendation Engine (`app/services/recommendation_service.py`, `app/engines/recommendation_prioritizer.py`)

**Purpose:** Convert findings into prioritized, actionable recommendations.

**Responsibilities:**
- Map each finding type to a recommendation template.
- Populate template with resource-specific evidence.
- Calculate estimated savings for each recommendation.
- Score recommendations: `severity_score × savings_score`.
- Return recommendations sorted by score descending.

**Inputs:** List of `ResourceFinding` objects, `CostAnomaly` objects.
**Outputs:** List of `Recommendation` objects with title, description, evidence, estimated_savings, priority, action_steps.

---

#### G. Pricing and Cost Estimation Engine (`app/engines/pricing_engine.py`, `app/engines/estimator/`)

**Purpose:** Estimate infrastructure costs from workload parameters.

**Responsibilities:**
- Load pricing catalog from repository.
- Apply workload parameters to formulas.
- Compute monthly and annual costs per architecture option.
- Compute migration and setup costs.
- Compute cost difference and break-even period.
- Record catalog version and formula version in every output.

**Inputs:** `EstimationScenario` (workload assumptions, selected architectures).
**Outputs:** `EstimationResult` with per-option breakdown, comparison, assumptions, limitations.

**Extensibility:** New architecture types are added by implementing `BaseEstimator` and
registering in the estimator registry. No existing code changes.

---

#### H. Anomaly Detection Module (`app/ml/anomaly_detection/`)

**Purpose:** Use ML to flag statistically unusual cost events with contextual features.

**Responsibilities:**
- Feature engineering: extract day-of-month, service category, rolling delta, normalized amount.
- Train Isolation Forest on historical billing features.
- Produce anomaly score (0–1, higher = more anomalous).
- Apply configurable threshold to classify as anomaly.
- Serialize and load trained model.

**Inputs (training):** Historical `BillingRecord` list (minimum 90 records recommended).
**Inputs (inference):** New `BillingRecord` or batch.
**Outputs:** `AnomalyScore` objects.

---

#### I. Forecasting Module (`app/ml/forecasting/`)

**Purpose:** Forecast future cloud spend.

**Responsibilities:**
- Preprocess billing records into daily Prophet-compatible time series.
- Train Prophet model with weekly and monthly seasonality.
- Produce forecast for configurable horizon (default: 90 days).
- Return forecast with upper and lower prediction intervals.
- Fall back to linear projection when data is insufficient.
- Evaluate using MAE, RMSE, and MAPE on a held-out period.

**Inputs:** Time series of daily total spend.
**Outputs:** `ForecastResult` with dates, predicted values, lower bound, upper bound, method used.

---

#### J. Data Ingestion and Normalization Layer (`data/repositories/`, `data/normalizers/`)

**Purpose:** Abstract data access behind a consistent interface.

**Responsibilities:**
- Repository classes expose typed methods (`get_billing_records`, `get_resources`, etc.).
- Concrete JSON repositories read from `data/datasets/`.
- Normalizer converts raw JSON records to typed internal domain objects.
- Future AWS repositories implement the same interfaces.

---

#### K. Synthetic Data Generator (`data/generators/`)

**Purpose:** Generate realistic, meaningful synthetic cloud billing and utilization data.

**Responsibilities:**
- Generate a fixed account with multiple services.
- Generate resources with metadata (type, region, tags).
- Generate 12 months of daily billing records per service with:
  - Realistic cost trends (gradual growth).
  - Monthly seasonality (higher mid-month, lower weekends).
  - Three deliberate anomaly spikes.
  - Two deliberately idle resources.
  - Four deliberately underutilized resources.
- Generate daily utilization metrics for each resource.
- Produce consistent cross-linked IDs across all datasets.
- Write output to `data/datasets/` as JSON files.

---

## 4. Data Flow Diagrams

### Cost Optimizer Request Flow

```
HTTP GET /api/v1/optimizer/findings
        │
        ▼
optimizer.py router
        │  validates query params
        ▼
ResourceAnalysisService.get_findings()
        │
        ├─► BillingRepository.get_billing_records(account_id, date_range)
        ├─► ResourceRepository.get_resources(account_id)
        ├─► UtilizationRepository.get_metrics(resource_ids, date_range)
        │
        ├─► IdleResourceDetector.detect(resources, metrics)
        ├─► UnderutilizationDetector.detect(resources, metrics)
        ├─► SpikeDetector.detect(billing_records)
        │
        ├─► SavingsCalculator.calculate(findings, billing_records)
        ├─► RecommendationPrioritizer.prioritize(findings)
        │
        ▼
FindingsResponse (JSON, with data_source: "synthetic")
```

### Estimator Request Flow

```
HTTP POST /api/v1/estimator/compare
        │
        ▼
estimator.py router
        │  validates EstimationRequest body
        ▼
EstimatorService.compare(request)
        │
        ├─► PricingCatalogRepository.get_pricing("lambda")
        ├─► PricingCatalogRepository.get_pricing("ec2")
        │
        ├─► LambdaEstimator.estimate(workload, lambda_pricing)
        ├─► EC2Estimator.estimate(workload, ec2_pricing)
        ├─► ComparisonEngine.compare(lambda_result, ec2_result, migration_params)
        │
        ▼
EstimationResponse (JSON, with catalog_version, disclaimer)
```

---

## 5. Configuration Architecture

### `app/config/settings.py`

Uses `pydantic-settings` with `BaseSettings`. All values come from environment variables
with fallback defaults for local development.

Key settings:
```python
APP_ENV: str                    # "development" | "production"
DATA_SOURCE: str                # "synthetic" | "aws_live"
SYNTHETIC_DATA_SEED: int        # Default: 42
LOG_LEVEL: str                  # Default: "INFO"
CORS_ORIGINS: list[str]         # Default: ["http://localhost:5173"]
API_PREFIX: str                 # Default: "/api/v1"
```

### `app/config/thresholds.py`

Configurable analysis thresholds — not environment variables (domain logic, not deployment config).

```python
IDLE_CPU_THRESHOLD: float = 1.0          # % average CPU — below this = idle
IDLE_NETWORK_THRESHOLD: float = 1.0      # MB/s average — below this = idle
IDLE_LOOKBACK_DAYS: int = 14             # Days of history for idle check

UNDERUTIL_CPU_THRESHOLD: float = 10.0   # % average CPU — below this = underutilized
UNDERUTIL_LOOKBACK_DAYS: int = 7        # Days of history for underutilization

SPIKE_LOOKBACK_DAYS: int = 30           # Rolling window for baseline
SPIKE_STDDEV_MULTIPLIER: float = 2.0    # Standard deviations above mean = spike

ANOMALY_SCORE_THRESHOLD: float = 0.6    # Isolation Forest score — above this = anomaly

SAVINGS_RECOMMENDATION_MIN_USD: float = 10.0  # Min monthly savings to surface recommendation
```

---

## 6. Error Handling Architecture

### Standard Error Response

All API errors use a consistent envelope:

```json
{
  "success": false,
  "error": {
    "code": "RESOURCE_NOT_FOUND",
    "message": "No resources found for account_id: acc_001",
    "detail": null
  },
  "metadata": {
    "request_id": "uuid",
    "timestamp": "2024-01-15T10:30:00Z"
  }
}
```

### Error Code Taxonomy

| Code | HTTP Status | Meaning |
|---|---|---|
| `VALIDATION_ERROR` | 422 | Request body or query param failed validation |
| `RESOURCE_NOT_FOUND` | 404 | Requested entity does not exist |
| `INSUFFICIENT_DATA` | 422 | Not enough historical data for ML operation |
| `PRICING_UNAVAILABLE` | 503 | Pricing catalog cannot be loaded |
| `INTERNAL_ERROR` | 500 | Unexpected server error |
| `DATA_SOURCE_ERROR` | 503 | Data repository unavailable |

### Global Exception Handler

`app/main.py` registers exception handlers for:
- `RequestValidationError` → 422 with field-level errors
- `HTTPException` → pass-through with envelope wrapping
- `Exception` → 500 with sanitized message (no stack traces in production)

---

## 7. Logging Architecture

- Library: Python standard `logging` module with structlog for structured output.
- Format: JSON in production, human-readable in development.
- Log levels: `DEBUG` (dev), `INFO` (production).
- Each request logs: method, path, status code, duration_ms, request_id.
- Each engine operation logs: operation name, input size, duration_ms.
- No financial amounts or resource IDs logged at DEBUG level in production.

---

## 8. CORS Configuration

Configured in `app/main.py` via FastAPI's `CORSMiddleware`.

Development: allow `http://localhost:5173` (Vite dev server).
Production: allow only the configured `CORS_ORIGINS` from settings.
Credentials: not required (no cookie-based auth in v1).

---

## 9. Frontend Architecture

### Routing

React Router v6 with three primary routes:

| Path | Component | Description |
|---|---|---|
| `/` | `OverviewPage` | Dashboard with spend summary, charts, top findings |
| `/optimization` | `OptimizationPage` | Full findings and recommendations list |
| `/estimator` | `EstimatorPage` | Infrastructure comparison form and results |

### State Management

No global state manager (no Redux, no Zustand) in v1.
State is managed at the page level using React hooks.
API calls use custom hooks in `src/hooks/` that wrap the API client functions.
Shared server state can be introduced with TanStack Query if caching becomes necessary (Phase 5 decision).

### API Client

`src/api/client.ts` creates a single Axios instance with:
- `baseURL` from `import.meta.env.VITE_API_BASE_URL`
- Request interceptor: adds request ID header.
- Response interceptor: unwraps the standard envelope, throws typed errors.

### Theme

Dark theme configured in `tailwind.config.ts`:

```
Background:   #0f172a (slate-900)
Surface:      #1e293b (slate-800)
Border:       #334155 (slate-700)
Primary:      #3b82f6 (blue-500)
Success:      #22c55e (green-500)
Warning:      #f59e0b (amber-500)
Danger:       #ef4444 (red-500)
Text primary: #f1f5f9 (slate-100)
Text muted:   #94a3b8 (slate-400)
```

### Synthetic Data Badge

`SyntheticDataBadge` component is displayed prominently on every page and in the page header.
It renders as an amber banner: "⚠ SYNTHETIC DATA — Not connected to a real AWS account."
This satisfies the requirement to clearly distinguish synthetic from real data.
