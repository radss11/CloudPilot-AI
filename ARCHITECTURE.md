# ARCHITECTURE.md — CloudPilot AI

**Version:** 2.0 (simplified)
**Status:** Current. Reflects approved scope reduction.

---

## Overview

CloudPilot AI is a full-stack web application with two products sharing one FastAPI backend
and one React frontend. The backend is a simple modular monolith — no microservices,
no unnecessary abstraction layers.

```
React Frontend (TypeScript + Vite + Tailwind + Recharts)
        │  HTTP REST (JSON)
        ▼
FastAPI Backend (Python 3.11)
  ├── app/api/v1/          ← route handlers (thin — call services, return responses)
  ├── app/services/        ← business logic (cost analysis, estimator)
  ├── app/schemas/         ← Pydantic request/response models
  ├── app/config/          ← settings (env vars) + thresholds (analysis constants)
  └── data/
      ├── datasets/        ← static JSON files (synthetic spending data)
      └── pricing/         ← pricing catalog JSON files
```

Data is loaded from JSON files using simple helper functions. No ORM, no abstract
repository classes, no normalizer layer.

---

## Repository Structure

```
cloudsense_ai/
├── AGENTS.md
├── ARCHITECTURE.md
├── DECISIONS.md
├── TASKS.md
├── DEVELOPMENT_LOG.md
├── PROJECT_CONTEXT.md
├── README.md
├── docs/
│   ├── REQUIREMENTS.md
│   ├── SYSTEM_DESIGN.md
│   ├── DATABASE_DESIGN.md
│   ├── API_DOCUMENTATION.md
│   ├── DEVELOPMENT_ROADMAP.md
│   ├── TESTING_STRATEGY.md
│   ├── DEPLOYMENT.md
│   └── handoffs/LATEST_HANDOFF.md
├── backend/
    ├── pyproject.toml
    ├── requirements.txt
    ├── requirements-dev.txt
    ├── .env.example
    ├── app/
    │   ├── main.py                  # FastAPI app factory, CORS, exception handlers
    │   ├── api/v1/
    │   │   ├── router.py            # registers all v1 route modules
    │   │   ├── health.py            # GET /api/v1/health
    │   │   ├── dashboard.py         # GET /api/v1/dashboard/* (T2.1)
    │   │   ├── optimizer.py          # GET /api/v1/optimizer/* (T2.1)
    │   │   └── estimator.py         # POST /api/v1/estimator/* + GET architectures (T3.1)
    │   ├── schemas/
    │   │   ├── common.py            # ApiResponse envelope, error helpers
    │   │   ├── dashboard.py         # dashboard payload models (T2.1)
    │   │   ├── optimizer.py         # optimizer payload models (T2.1)
    │   │   └── estimator.py         # estimator request/response models (T3.1)
    │   ├── services/
    │   │   ├── cost_service.py      # aggregation, findings, recommendations (T2.1)
    │   │   └── estimator_service.py # estimator calculations, comparison, options (T3.1)
    │   └── config/
    │       ├── settings.py          # pydantic-settings from env vars
    │       └── thresholds.py        # analysis constants
    ├── data/
    │   ├── datasets/                # static synthetic JSON files
    │   │   ├── account.json
    │   │   ├── resources.json
    │   │   ├── billing.json
    │   │   └── utilization.json
    │   ├── loader.py                # simple JSON loader (6 public functions)
    │   └── pricing/
    │       ├── ec2_pricing.json
    │       ├── lambda_pricing.json
    │       ├── s3_pricing.json
    │       ├── rds_pricing.json
    │       └── README.md
    └── tests/
        ├── conftest.py
        ├── test_settings.py
        ├── test_pricing_catalog.py  # (T1.2)
        ├── test_dataset.py          # (T1.3)
        ├── test_cost_analysis.py    # service-level optimizer tests (T2.1)
        ├── test_estimator.py       # service-level estimator tests (T3.1)
        └── test_api/
            ├── test_health_route.py
            ├── test_dashboard.py    # (T2.1)
            ├── test_optimizer.py    # (T2.1)
            └── test_estimator.py   # (T3.1)
└── frontend/                          # single frontend app (T1.4)
    ├── package.json, tsconfig.json, tsconfig.node.json
    ├── vite.config.ts, vitest.config.ts
    ├── tailwind.config.ts, postcss.config.js, index.html
    ├── .env.example                   # VITE_API_BASE_URL
    └── src/
        ├── main.tsx, App.tsx, index.css, vite-env.d.ts
        ├── constants/routes.ts
        ├── api/                     # client.ts (fetch envelope unwrap) + dashboard.ts + optimizer.ts + estimator.ts (+ client test)
        ├── types/api.ts             # payload interfaces; Finding & EstimateRequest as discriminated unions
        ├── hooks/useApi.ts          # one generic {data, loading, error, retry} hook
        ├── utils/format.ts         # currency/percent/chart-date formatting
        ├── components/layout/       # AppShell, Sidebar, Header
        ├── components/common/       # MetricCard (+ test), LoadingSpinner, ErrorState, EmptyState, SyntheticDataBadge (+ test)
        ├── components/charts/       # SpendingTrendChart, ServiceBreakdownChart (+ chart smoke tests)
        ├── components/optimizer/    # FindingCard, RecommendationCard (+ test)
        ├── components/estimator/    # config, ServiceSelector, ConfigForm, ComparisonForm, EstimateResults, CostBreakdown, ComparisonResults, PricingDisclaimer
        ├── pages/                   # OverviewPage (+ test), OptimizationPage (+ test), EstimatorPage (+ test)
        ├── test/setup.ts            # jest-dom + ResizeObserver mock for Recharts under jsdom
        └── App.test.tsx
```

Files listed for future phases are noted — do not create them until that phase begins.

---

## Data Loading

Dataset and pricing JSON files are loaded through the simple functions in
`backend/data/loader.py` (implemented in T1.3):

```python
load_account()          # dict — the single demo account
load_resources()        # list[dict] — 7 cloud resources
load_billing()          # list[dict] — 630 daily billing records
load_utilization()      # list[dict] — 450 daily utilization records
load_dataset(name)      # any dataset file, e.g. load_dataset("billing.json")
load_pricing(name)      # pricing catalog file, e.g. load_pricing("ec2_pricing.json")
```

Paths resolve relative to the loader module, so loading works from any working
directory. Missing files raise `FileNotFoundError`; malformed JSON raises `ValueError`.
No repository classes. No abstract interfaces. No normalizer layer.

---

## Configuration

**`app/config/settings.py`** — `pydantic-settings` BaseSettings:

```python
app_env: str = "development"       # development | production | test
data_source: str = "synthetic"     # synthetic | aws_live (aws_live not implemented in v1)
log_level: str = "INFO"
api_prefix: str = "/api/v1"
cors_origins: str = "http://localhost:5173,http://localhost:3000"
```

**`backend/app/config/thresholds.py`** — analysis constants (not env vars). Actual names
and values (Phase 2 services import from here):

```python
UNDERUTIL_CPU_THRESHOLD = 10.0        # % avg CPU below which resource is flagged
DOWNSIZE_SAVINGS_FACTOR = 0.50        # assumed recoverable fraction when downsizing
SPIKE_STDDEV_MULTIPLIER = 2.0         # std deviations above rolling mean = spike
SAVINGS_RECOMMENDATION_MIN_USD = 10.0 # min monthly savings to show a recommendation
```

The file also defines idle-detection constants (`IDLE_CPU_THRESHOLD`, `IDLE_NETWORK_THRESHOLD`,
`IDLE_LOOKBACK_DAYS`, `IDLE_MIN_DATA_COVERAGE`, `UNDERUTIL_LOOKBACK_DAYS`,
`SPIKE_LOOKBACK_DAYS`, `SPIKE_MIN_BASELINE_DAYS`) and ML constants
(`ANOMALY_SCORE_THRESHOLD`, `ANOMALY_CONTAMINATION`, `PRIORITY_SAVINGS_WEIGHT`).

---

## API Response Envelope

All responses use a standard shape (defined in `app/schemas/common.py`):

```json
{
  "success": true,
  "data": { ... },
  "metadata": {
    "data_source": "synthetic",
    "request_id": "uuid",
    "timestamp": "2024-01-15T10:30:00Z"
  }
}
```

---

## Frontend (T1.4 scaffold, extended in T2.2 and T3.2)

Single frontend application in `frontend/` — later phases extend it rather than adding
a second app. React + Vite + TypeScript (strict) + Tailwind CSS, React Router v6,
Recharts for charts, Vitest + React Testing Library.

```
frontend/src/
├── main.tsx                       # BrowserRouter mount
├── App.tsx                        # route table only (tests wrap it in MemoryRouter)
├── index.css                      # Tailwind directives
├── constants/routes.ts            # ROUTES.overview / optimization / estimator
├── api/                           # client.ts (fetch + envelope unwrap) + dashboard.ts + optimizer.ts + estimator.ts
├── types/api.ts                   # payload interfaces; Finding & EstimateRequest as discriminated unions
├── hooks/useApi.ts                # one generic {data, loading, error, retry} data hook
├── utils/format.ts                # formatUsd / formatSignedPercent / chart date labels
├── components/layout/             # AppShell, Sidebar, Header
├── components/common/             # MetricCard, LoadingSpinner, ErrorState, EmptyState, SyntheticDataBadge
├── components/charts/             # SpendingTrendChart (daily totals), ServiceBreakdownChart (bars)
├── components/optimizer/          # FindingCard, RecommendationCard
├── components/estimator/          # config, ServiceSelector, ConfigForm, ComparisonForm, EstimateResults, CostBreakdown, ComparisonResults, PricingDisclaimer
├── pages/                         # OverviewPage, OptimizationPage, EstimatorPage
└── test/setup.ts                  # jest-dom + ResizeObserver mock for Recharts under jsdom
```

Three routes: `/` (Overview), `/optimization` (Optimization), `/estimator`
(Infrastructure Cost Estimator). Overview renders summary
metric cards — latest-month total spend, month-over-month change over the equivalent
day window, monthly savings, one-time excess spend — plus the daily spending trend and
service breakdown charts, and links to the Optimization page. Optimization renders
separate monthly/one-time savings cards, the findings list (both finding types), and
recommendations with action steps and calculation basis; monthly and one-time savings
are never combined. Loading, error-with-retry, and empty states exist per API request.
The API layer uses `fetch` — no axios — and unwraps the standard envelope; the base URL
comes from `VITE_API_BASE_URL`. The `SyntheticDataBadge` renders in the header on every
page, stating that the app uses synthetic demo data and is not connected to a real AWS
account. Dark theme uses Tailwind's default slate/blue palette with amber reserved for
the synthetic-data badge; savings render green, adverse spend changes red. State stays
at page level via the shared `useApi` hook; no global state manager. Scripts:
`npm run dev`, `npm run build` (`tsc --noEmit` + Vite), `npm run test` (Vitest).

---

## Cloud Cost Optimizer Service (implemented in T2.1)

`backend/app/services/cost_service.py` provides the optimizer's business logic as plain
functions: monthly and daily spend aggregation; a month-over-month comparison that uses
the same day-of-month window on both sides; per-service breakdown; underutilization
detection against `UNDERUTIL_CPU_THRESHOLD` with savings = monthly cost ×
`DOWNSIZE_SAVINGS_FACTOR` (`savings_type: "monthly"`); spike detection against a rolling
mean + `SPIKE_STDDEV_MULTIPLIER` × std over the full `SPIKE_LOOKBACK_DAYS` window with
consecutive days grouped into one event (`savings_type: "one_time"`); and recommendation
building with evidence, action steps, calculation basis, and filtering by
`SAVINGS_RECOMMENDATION_MIN_USD`. Monthly and one-time savings totals are always reported
separately. Routes in `app/api/v1/dashboard.py` and `app/api/v1/optimizer.py` validate
payloads against the Pydantic models in `app/schemas/` and wrap them in the standard
envelope.

## Principles

- Do one thing per file. Keep services thin.
- No class where a function suffices.
- No abstraction where a direct call is clearer.
- Thresholds live in `config/thresholds.py` — not scattered through service code.
- Pricing values live in JSON catalogs — not hardcoded in service code.
- Every API response labels its data source: `"data_source": "synthetic"`.
