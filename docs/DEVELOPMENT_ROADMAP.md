# DEVELOPMENT_ROADMAP.md — CloudPilot AI

**Version:** 2.1 (reconciled with TASKS.md after T1.3)

---

## Phase Overview

| Phase | Name | Status |
|---|---|---|
| Phase 1 | Foundation — backend scaffold + data files + frontend scaffold | ✅ Complete |
| Phase 2 | Cloud Cost Optimizer — backend + frontend | ✅ Complete |
| Phase 3 | Infrastructure Cost Estimator — backend + frontend | 🔄 Next (T3.1) |
| Phase 4 | ML (anomaly detection + forecasting) | ⬜ Deferred — evaluate before starting |
| Phase 5 | Polish, testing, Docker, final documentation | ⬜ Not started |

---

## Phase 1 — Foundation

### T1.1 — Backend scaffold ✅ COMPLETE

FastAPI application factory, settings (`pydantic-settings`), analysis thresholds,
common response schemas, health endpoint (`GET /api/v1/health`), pytest configuration.
25 tests passing (10 health-route + 15 settings).

### T1.2 — Pricing catalog JSON files ✅ COMPLETE

Four pricing catalog JSON files plus a README, all in `backend/data/pricing/`, plus
`backend/tests/test_pricing_catalog.py`. 50 tests passing.

**Implemented catalog contents** (region `ap-south-1`, currency USD, all values labelled
illustrative demo values, not official AWS prices):

- `ec2_pricing.json` — 5 instance types: t3.micro, t3.small, t3.medium, t3.large, m5.large,
  with hourly on-demand rates, vCPU/memory specs, gp3 storage and data-transfer rates.
- `lambda_pricing.json` — 4 memory configurations: 128, 512, 1024, 2048 MB, with
  per-GB-second compute and per-million-request rates.
- `s3_pricing.json` — 6 storage classes: Standard, Intelligent-Tiering, Standard-IA,
  Glacier Instant Retrieval, Glacier Flexible Retrieval, Glacier Deep Archive, with
  per-GB-month storage rates and retrieval fees. Omitted charges (requests, monitoring fee,
  minimum-duration surcharges) are documented in the file's notes.
- `rds_pricing.json` — 3 instance configurations: db.t3.micro, db.t3.medium, db.m5.large
  (MySQL 8.0, Single-AZ), with hourly rates and gp2 storage rate.

### T1.3 — Synthetic dataset and simple JSON loader ✅ COMPLETE

Static, deterministic JSON dataset plus a plain-function loader. 50 tests passing.
Total backend test count after T1.3: 125 passed, 0 failed.

**Implemented dataset** (all records labelled `is_synthetic: true`, account
`acc_demo_001`, region `ap-south-1`):

- `backend/data/datasets/account.json` — 1 demo AWS account.
- `backend/data/datasets/resources.json` — 7 resources: 2 EC2 (prod + staging),
  2 RDS (main + analytics), 2 S3 (assets + logs), 1 Lambda.
- `backend/data/datasets/billing.json` — 630 daily billing records covering 90 days
  (2024-07-01 to 2024-09-28), one record per resource per day. Includes gradual
  ~1.5%/month cost growth and a deliberate EC2 spike on 2024-08-19/20/21 (~4× normal)
  for spike-detection demonstration.
- `backend/data/datasets/utilization.json` — 450 daily utilization records for the
  5 compute resources. The staging EC2 averages ~6% CPU (underutilization demo);
  production EC2 averages ~45% (healthy).
- `backend/data/datasets/README.md` — dataset documentation.
- `backend/data/loader.py` — simple loader with 6 public functions:
  `load_account`, `load_resources`, `load_billing`, `load_utilization`,
  `load_dataset`, `load_pricing`. Paths resolve relative to the module, so it works
  from any working directory. Missing files raise `FileNotFoundError`; malformed JSON
  raises `ValueError`.

### T1.4 — Frontend scaffold ✅ COMPLETE

Single frontend application in `frontend/` (later phases extend it; they do not create
a second frontend). Verified: 6 tests passing and a clean strict-TypeScript production build.

**Implemented files:**
```
frontend/
├── package.json, tsconfig.json, tsconfig.node.json
├── vite.config.ts, vitest.config.ts
├── tailwind.config.ts, postcss.config.js, index.html
├── .env.example (VITE_API_BASE_URL), .gitignore
└── src/
    ├── main.tsx (BrowserRouter), App.tsx (route table)
    ├── index.css (Tailwind directives), vite-env.d.ts
    ├── constants/routes.ts
    ├── components/layout/AppShell.tsx, Sidebar.tsx, Header.tsx
    ├── components/common/SyntheticDataBadge.tsx (+ test)
    ├── pages/OverviewPage.tsx, OptimizationPage.tsx, EstimatorPage.tsx
    ├── test/setup.ts
    └── App.test.tsx
```

**Acceptance criteria (all met):** `npm run dev`, `npm run build` (strict TypeScript +
Vite), `npm run test` scripts provided; routes `/`, `/optimization`, `/estimator` render
placeholder content inside the shared layout; the synthetic-data badge is visible on
every page; 6 Vitest + RTL tests pass (routing/navigation, badge text, badge on every route).

---

## Phase 2 — Cloud Cost Optimizer

### T2.1 — Backend: cost analysis service + API routes ✅ COMPLETE

Implemented and verified (backend suite: 189 passed, 0 failed; live endpoint smoke test
of all five routes returned the standard envelope with `data_source: "synthetic"`).

**Files created:** `app/services/__init__.py`, `app/services/cost_service.py`,
`app/schemas/dashboard.py`, `app/schemas/optimizer.py`, `app/api/v1/dashboard.py`,
`app/api/v1/optimizer.py`, `tests/test_cost_analysis.py`,
`tests/test_api/test_dashboard.py`, `tests/test_api/test_optimizer.py`.
**Files modified:** `app/api/v1/router.py` (dashboard + optimizer routers registered).

**Behaviour:** spending aggregation (monthly + daily totals); month-over-month change
computed over the same day-of-month window (September 1–28 vs August 1–28); service-wise
breakdown with per-service change; underutilization detection against
`UNDERUTIL_CPU_THRESHOLD` with savings = monthly cost × `DOWNSIZE_SAVINGS_FACTOR`
(savings_type `monthly`); spike detection against rolling mean +
`SPIKE_STDDEV_MULTIPLIER` × std over the full `SPIKE_LOOKBACK_DAYS` window, consecutive
days grouped into one event, savings = summed excess (`savings_type` `one_time`);
recommendations with evidence, action steps, and calculation basis, filtered by
`SAVINGS_RECOMMENDATION_MIN_USD`; savings totals always reported separately per category.
Endpoints: `/dashboard/summary`, `/dashboard/spending-history` (monthly + daily series),
`/dashboard/service-breakdown`, `/optimizer/findings`, `/optimizer/recommendations`.

### T2.2 — Frontend: extend the existing frontend with Overview and Optimization pages ✅ COMPLETE

Built on the T1.4 scaffold — no second frontend created. Verified: 27 frontend tests
passing across 8 files, and a clean strict-TypeScript production build.

**Files added:** `src/types/api.ts`, `src/api/client.ts` (+ test), `src/api/dashboard.ts`,
`src/api/optimizer.ts`, `src/hooks/useApi.ts` (one generic data hook),
`src/utils/format.ts`, `src/components/common/MetricCard.tsx` (+ test),
`LoadingSpinner.tsx`, `ErrorState.tsx`, `EmptyState.tsx`,
`src/components/charts/SpendingTrendChart.tsx` and `ServiceBreakdownChart.tsx` (+ chart
smoke tests), `src/components/optimizer/FindingCard.tsx` and `RecommendationCard.tsx`
(+ test), and page tests for Overview and Optimization. `src/test/setup.ts` gained a
minimal ResizeObserver mock required by Recharts under jsdom.

**Behaviour:** Overview renders spend summary cards (latest-month total, MoM change over
the equivalent day window, monthly savings, one-time excess, window size), the daily
spending trend chart, the service breakdown chart, and a link to the Optimization page.
Optimization renders separate monthly/one-time savings cards, the findings list (both
finding types), and recommendations with action steps and calculation basis. Loading,
error-with-retry, and empty states exist per request. Savings categories are never merged.
The API layer uses `fetch` (no axios) and unwraps the standard envelope; pages consume the
T2.1 endpoints unchanged.

---

## Phase 3 — Infrastructure Cost Estimator

### T3.1 — Backend: estimator service + API routes ⬜ NOT STARTED

`app/services/estimator_service.py` — EC2 and Lambda cost formulas driven by the
T1.2 pricing catalog, plus S3 storage-class and basic RDS estimates, cost difference
and break-even calculation.
`app/api/v1/estimator.py` and `app/schemas/estimator.py`.

**Key endpoints:**
- `POST /api/v1/estimator/compare`
- `GET /api/v1/estimator/architectures`

### T3.2 — Frontend: extend the existing frontend with the Estimator page ⬜ NOT STARTED

Build on the T1.4 scaffold — add the Estimator page to the existing `frontend/`
application; do not create a second frontend. Workload input form with validation,
per-option cost breakdown, assumptions panel, cost difference and break-even display,
and the illustrative-pricing disclaimer.

---

## Phase 4 — ML (deferred — evaluate before starting)

Assess whether the deterministic spike detector is sufficient for the anomaly demo.
Assess whether a linear trend is sufficient for the forecasting demo.
Only add Isolation Forest / Prophet if they provide clearly better demonstration value.

- T4.1 — Anomaly detection (evaluate if justified over the spike detector). DEFERRED.
- T4.2 — Forecasting (evaluate if justified over a linear trend). DEFERRED.

---

## Phase 5 — Polish, Testing, Docker, Final Documentation

- T5.1 — UI polish and responsive layout.
- T5.2 — Fill test coverage gaps.
- T5.3 — Dockerfiles and `docker-compose.yml`.
- T5.4 — Final README and documentation review.
