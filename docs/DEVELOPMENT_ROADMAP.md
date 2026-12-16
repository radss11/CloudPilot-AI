# DEVELOPMENT_ROADMAP.md — CloudPilot AI

**Version:** 1.0.0

---

## Phase Overview

| Phase | Name | Status |
|---|---|---|
| Phase 0 | Architecture and Project Specification | ✅ COMPLETE |
| Phase 1 | Project Foundation and Synthetic Data | ⬜ NOT STARTED |
| Phase 2 | Cloud Cost Optimizer | ⬜ NOT STARTED |
| Phase 3 | Infrastructure Cost Estimator | ⬜ NOT STARTED |
| Phase 4 | Machine Learning Integration | ⬜ NOT STARTED |
| Phase 5 | Frontend Completion and Integration | ⬜ NOT STARTED |
| Phase 6 | Testing, Dockerization and Deployment | ⬜ NOT STARTED |

---

## Phase 1 — Project Foundation and Synthetic Data

**Goal:** Runnable project skeleton. Synthetic data generates successfully. Backend API serves health check. Frontend renders with routing.

### Task 1.1 — Backend Project Scaffold

**ID:** T1.1
**Status:** NOT STARTED
**Objective:** Create the FastAPI project structure, install dependencies, and confirm the app starts.

**Files to create:**
```
backend/pyproject.toml
backend/requirements.txt
backend/requirements-dev.txt
backend/.env.example
backend/app/__init__.py
backend/app/main.py
backend/app/config/__init__.py
backend/app/config/settings.py
backend/app/config/thresholds.py
backend/app/api/__init__.py
backend/app/api/v1/__init__.py
backend/app/api/v1/router.py
backend/app/api/v1/health.py
backend/app/schemas/__init__.py
backend/app/schemas/common.py
```

**Dependencies:** None — this is the foundation.

**Acceptance criteria:**
- `uvicorn app.main:app --reload` starts without errors.
- `GET /api/v1/health` returns `{"status": "healthy"}`.
- All environment variables load from `.env` with defaults.
- `pytest` runs (even with zero tests).

**Tests required:**
- `test_api/test_health_route.py`: health endpoint returns 200.

**Deliverables:** Running FastAPI skeleton, settings module, health endpoint.

---

### Task 1.2 — Pricing Catalog Files

**ID:** T1.2
**Status:** NOT STARTED
**Objective:** Create the pricing catalog JSON files with all required fields.

**Files to create:**
```
backend/data/pricing/lambda_pricing.json
backend/data/pricing/ec2_pricing.json
backend/data/pricing/s3_pricing.json
backend/data/pricing/rds_pricing.json
backend/data/pricing/README.md
```

**Dependencies:** T1.1

**Acceptance criteria:**
- Each file is valid JSON and contains `version`, `effective_date`, `disclaimer`, and `pricing` keys.
- EC2 pricing includes at least 9 instance types.
- Lambda pricing includes all memory options.
- Files load without error.

**Tests required:**
- `test_repositories.py`: JSON pricing files load and validate without error.

---

### Task 1.3 — Data Repository Layer

**ID:** T1.3
**Status:** NOT STARTED
**Objective:** Create abstract repository interfaces and concrete JSON implementations.

**Files to create:**
```
backend/data/repositories/__init__.py
backend/data/repositories/base.py
backend/data/repositories/billing_repository.py
backend/data/repositories/resource_repository.py
backend/data/repositories/utilization_repository.py
backend/data/repositories/pricing_repository.py
backend/data/normalizers/__init__.py
backend/data/normalizers/data_normalizer.py
```

**Dependencies:** T1.2

**Acceptance criteria:**
- Each repository returns typed Python objects, not raw dicts.
- Repositories validate records on load; invalid records are logged and skipped.
- All repository methods match the abstract interface signatures.
- Repositories can be constructed without a dataset file (returns empty list with a warning).

**Tests required:**
- `test_repositories.py`: each repository loads and returns correctly typed objects.
- `test_repositories.py`: foreign key validation works (resource_id in billing must exist in resources).

---

### Task 1.4 — Synthetic Data Generator

**ID:** T1.4
**Status:** NOT STARTED
**Objective:** Generate a complete, internally consistent synthetic dataset with deliberate patterns.

**Files to create:**
```
backend/data/generators/__init__.py
backend/data/generators/synthetic_generator.py
backend/data/generators/billing_generator.py
backend/data/generators/resource_generator.py
backend/data/generators/utilization_generator.py
backend/data/datasets/README.md
```

**Files generated (output):**
```
backend/data/datasets/accounts.json
backend/data/datasets/resources.json
backend/data/datasets/billing_records.json
backend/data/datasets/utilization_metrics.json
```

**Dependencies:** T1.3

**Acceptance criteria:**
- Running the generator with `--seed 42` twice produces identical output.
- Output contains exactly 1 account, 20 resources, 365+ daily billing records per service, 7,300+ utilization records.
- At least 2 resources have idle metrics (avg CPU < 1%).
- At least 4 resources have underutilized metrics (avg CPU 1–10%).
- At least 3 billing spike days exist (amount > 4× rolling mean for that service).
- All foreign key relationships are valid (no orphaned resource_ids).
- All billing amounts are >= 0.

**Tests required:**
- `test_synthetic_generator.py`: all acceptance criteria above have corresponding tests.

---

### Task 1.5 — Frontend Project Scaffold

**ID:** T1.5
**Status:** NOT STARTED
**Objective:** Create the React + Vite + TypeScript + Tailwind frontend skeleton with routing.

**Files to create:**
```
frontend/package.json
frontend/tsconfig.json
frontend/tsconfig.node.json
frontend/vite.config.ts
frontend/vitest.config.ts
frontend/tailwind.config.ts
frontend/postcss.config.js
frontend/index.html
frontend/.env.example
frontend/src/main.tsx
frontend/src/App.tsx
frontend/src/vite-env.d.ts
frontend/src/constants/routes.ts
frontend/src/constants/theme.ts
frontend/src/pages/Overview/OverviewPage.tsx      (placeholder)
frontend/src/pages/Optimization/OptimizationPage.tsx  (placeholder)
frontend/src/pages/Estimator/EstimatorPage.tsx    (placeholder)
frontend/src/components/layout/AppShell.tsx
frontend/src/components/layout/Sidebar.tsx
frontend/src/components/layout/Header.tsx
frontend/src/components/common/SyntheticDataBadge.tsx
```

**Dependencies:** T1.1 (conceptually — no code dependency)

**Acceptance criteria:**
- `npm run dev` starts without errors.
- `npm run build` completes without errors.
- Three routes render (`/`, `/optimization`, `/estimator`) — placeholder content acceptable.
- `SyntheticDataBadge` renders on all pages.
- Dark theme is applied from Tailwind config.
- TypeScript strict mode is enabled and no type errors exist.

**Tests required:**
- `SyntheticDataBadge.test.tsx`: badge renders and contains "SYNTHETIC".
- `App.test.tsx`: all three routes render without crashing.

---

## Phase 2 — Cloud Cost Optimizer

**Goal:** Backend analysis engines work and return meaningful findings from synthetic data. API endpoints respond. Basic frontend displays results.

### Task 2.1 — Domain Schemas

**ID:** T2.1
**Status:** NOT STARTED
**Objective:** Define all Pydantic schemas for the optimizer domain.

**Files to create:**
```
backend/app/schemas/resource.py
backend/app/schemas/optimizer.py
backend/app/schemas/dashboard.py
backend/app/schemas/anomaly.py
backend/app/schemas/forecast.py
```

**Acceptance criteria:**
- All schemas have field-level validation rules.
- All schemas have example values in `model_config`.
- Schemas match the API specification in `docs/API_DOCUMENTATION.md`.

---

### Task 2.2 — Cost Aggregation Engine

**ID:** T2.2
**Status:** NOT STARTED
**Objective:** Implement service-wise and monthly cost aggregation.

**Files to create:**
```
backend/app/engines/cost_aggregation.py
backend/tests/test_cost_aggregation.py
```

**Acceptance criteria:**
- `aggregate_by_service()` returns services sorted by spend descending.
- `monthly_totals()` returns months in chronological order.
- Month-over-month change is correct.
- Edge case: empty billing records returns empty result, not exception.

---

### Task 2.3 — Idle and Underutilization Detectors

**ID:** T2.3
**Status:** NOT STARTED
**Objective:** Implement idle and underutilization detection engines.

**Files to create:**
```
backend/app/engines/idle_resource_detector.py
backend/app/engines/underutilization_detector.py
backend/tests/test_idle_resource_detector.py
backend/tests/test_underutilization_detector.py
```

**Acceptance criteria:**
- Detectors correctly identify the deliberately idle/underutilized resources in synthetic data.
- Thresholds are read from `config/thresholds.py`, not hardcoded.
- Insufficient data (< 70% lookback coverage) does not produce a finding.
- Evidence fields contain the actual metric values used.

---

### Task 2.4 — Spike Detector

**ID:** T2.4
**Status:** NOT STARTED
**Objective:** Implement the rolling standard deviation spike detector.

**Files to create:**
```
backend/app/engines/spike_detector.py
backend/tests/test_spike_detector.py
```

**Acceptance criteria:**
- Detector finds the 3 deliberate spikes in synthetic billing data.
- Weekend dips do not trigger false spikes.
- Edge case: fewer than 7 prior days → record skipped.
- Z-score is correct to 2 decimal places.

---

### Task 2.5 — Savings Calculator and Recommendation Prioritizer

**ID:** T2.5
**Status:** NOT STARTED
**Objective:** Calculate savings estimates and produce prioritized recommendations.

**Files to create:**
```
backend/app/engines/savings_calculator.py
backend/app/engines/recommendation_prioritizer.py
backend/tests/test_savings_calculator.py
```

**Acceptance criteria:**
- Idle resource savings = full monthly cost.
- Underutilized savings = 50% of monthly cost with formula recorded.
- Priority score calculation matches documented formula.
- Recommendations sorted correctly.
- Recommendations below `SAVINGS_RECOMMENDATION_MIN_USD` are excluded.

---

### Task 2.6 — Optimizer Services and API Routes

**ID:** T2.6
**Status:** NOT STARTED
**Objective:** Wire engines through services to API endpoints.

**Files to create:**
```
backend/app/services/cost_analysis_service.py
backend/app/services/resource_analysis_service.py
backend/app/services/waste_detection_service.py
backend/app/services/recommendation_service.py
backend/app/api/v1/dashboard.py
backend/app/api/v1/optimizer.py
backend/tests/test_api/test_dashboard_routes.py
backend/tests/test_api/test_optimizer_routes.py
```

**Acceptance criteria:**
- `GET /api/v1/dashboard/summary` returns 200 with correct structure.
- `GET /api/v1/dashboard/spending-history` returns monthly totals.
- `GET /api/v1/dashboard/service-breakdown` returns service data.
- `GET /api/v1/optimizer/findings` returns findings including at least 6 (2 idle + 4 underutil).
- `GET /api/v1/optimizer/recommendations` returns sorted recommendations.
- All responses include `"data_source": "synthetic"` in metadata.
- All routes return 422 on invalid parameters.

---

### Task 2.7 — Optimizer Frontend

**ID:** T2.7
**Status:** NOT STARTED
**Objective:** Build the Overview and Optimization pages with real API data.

**Files to create/modify:**
```
frontend/src/api/client.ts
frontend/src/api/dashboard.ts
frontend/src/api/optimizer.ts
frontend/src/types/api.ts
frontend/src/types/dashboard.ts
frontend/src/types/optimizer.ts
frontend/src/hooks/useDashboard.ts
frontend/src/hooks/useOptimizer.ts
frontend/src/components/common/MetricCard.tsx
frontend/src/components/common/LoadingSpinner.tsx
frontend/src/components/common/ErrorBoundary.tsx
frontend/src/components/common/EmptyState.tsx
frontend/src/components/charts/MonthlySpendChart.tsx
frontend/src/components/charts/ServiceBreakdownChart.tsx
frontend/src/components/optimizer/FindingCard.tsx
frontend/src/components/optimizer/FindingsList.tsx
frontend/src/components/optimizer/RecommendationCard.tsx
frontend/src/pages/Overview/OverviewPage.tsx
frontend/src/pages/Optimization/OptimizationPage.tsx
```

**Acceptance criteria:**
- Overview page loads and displays 6 metric cards with real data.
- Monthly spend chart renders with 12 months of data.
- Service breakdown chart renders correctly.
- Optimization page shows findings list with severity badges.
- Recommendations show estimated savings and action steps.
- Loading states display during API calls.
- Error states display on API failures with retry option.

---

## Phase 3 — Infrastructure Cost Estimator

### Task 3.1 — Pricing Engine and Estimator Base

**ID:** T3.1
**Status:** NOT STARTED
**Objective:** Implement the pricing engine and abstract estimator base class.

**Files to create:**
```
backend/app/engines/pricing_engine.py
backend/app/engines/estimator/__init__.py
backend/app/engines/estimator/base_estimator.py
backend/tests/test_pricing_engine.py
```

**Acceptance criteria:**
- PricingEngine loads catalog from repository.
- PricingEngine raises `PRICING_UNAVAILABLE` if catalog is missing.
- BaseEstimator defines the required interface.
- Estimator registry is defined.

---

### Task 3.2 — Lambda and EC2 Estimators

**ID:** T3.2
**Status:** NOT STARTED
**Objective:** Implement Lambda and EC2 cost estimation with formulas.

**Files to create:**
```
backend/app/engines/estimator/lambda_estimator.py
backend/app/engines/estimator/ec2_estimator.py
backend/tests/test_lambda_estimator.py
backend/tests/test_ec2_estimator.py
```

**Acceptance criteria:**
- Lambda compute cost formula is correct (GB-seconds × rate).
- Lambda API Gateway cost added when `include_api_gateway=True`.
- EC2 compute cost = instances × hours × rate × discount.
- EC2 EBS cost = storage_gb × instances × rate.
- Break-even calculation is correct.
- All formulas are recorded in the response.
- Pricing catalog version is recorded in the response.

---

### Task 3.3 — Comparison Engine, Service, and Routes

**ID:** T3.3
**Status:** NOT STARTED
**Objective:** Wire the estimators through comparison engine to API.

**Files to create:**
```
backend/app/engines/estimator/comparison_engine.py
backend/app/services/estimator_service.py
backend/app/api/v1/estimator.py
backend/app/schemas/estimator.py
backend/tests/test_comparison_engine.py
backend/tests/test_api/test_estimator_routes.py
```

**Acceptance criteria:**
- `POST /api/v1/estimator/compare` returns correct costs for a known input.
- Disclaimer is present in every response.
- Catalog version is present in every response.
- `GET /api/v1/estimator/architectures` lists Lambda and EC2.
- Invalid instance type returns 422.

---

### Task 3.4 — Estimator Frontend

**ID:** T3.4
**Status:** NOT STARTED
**Objective:** Build the Estimator page with form, results, and comparison view.

**Files to create/modify:**
```
frontend/src/api/estimator.ts
frontend/src/types/estimator.ts
frontend/src/hooks/useEstimator.ts
frontend/src/components/estimator/WorkloadForm.tsx
frontend/src/components/estimator/ComparisonResultCard.tsx
frontend/src/components/estimator/CostBreakdownTable.tsx
frontend/src/components/estimator/AssumptionsPanel.tsx
frontend/src/pages/Estimator/EstimatorPage.tsx
```

**Acceptance criteria:**
- Form validates all fields before submission.
- Results show monthly and annual costs for both architectures.
- Cost breakdown shows line items for each cost component.
- Assumptions panel shows all assumptions and formulas used.
- Disclaimer renders prominently.
- Pricing catalog version is displayed.

---

## Phase 4 — Machine Learning Integration

### Task 4.1 — Anomaly Detection Training Pipeline

**ID:** T4.1
**Status:** NOT STARTED
**Objective:** Implement feature engineering, model training, and serialization.

**Files to create:**
```
backend/app/ml/anomaly_detection/__init__.py
backend/app/ml/anomaly_detection/feature_engineering.py
backend/app/ml/anomaly_detection/trainer.py
backend/app/ml/anomaly_detection/detector.py
backend/tests/test_anomaly_detection.py
backend/ml/models/.gitkeep
```

**Acceptance criteria:**
- Feature engineering produces the 8 required features.
- Trainer produces a serialized model at `ml/models/anomaly_detector.pkl`.
- Known spikes in synthetic data score above threshold.
- Weekend dips score below threshold.
- Model round-trips correctly through serialization.

---

### Task 4.2 — Anomaly API Route

**ID:** T4.2
**Status:** NOT STARTED
**Objective:** Wire anomaly detection to the API.

**Files to create:**
```
backend/app/services/anomaly_service.py
backend/app/api/v1/anomalies.py
backend/tests/test_api/test_anomaly_routes.py
```

**Acceptance criteria:**
- `GET /api/v1/anomalies` returns the 3 planted anomalies.
- Filtering by service works.
- Date range filtering works.
- Response includes anomaly score, detection method, and features used.

---

### Task 4.3 — Forecasting Pipeline

**ID:** T4.3
**Status:** NOT STARTED
**Objective:** Implement Prophet forecasting with linear fallback.

**Files to create:**
```
backend/app/ml/forecasting/__init__.py
backend/app/ml/forecasting/preprocessor.py
backend/app/ml/forecasting/forecaster.py
backend/app/ml/forecasting/evaluator.py
backend/tests/test_forecasting.py
```

**Acceptance criteria:**
- Prophet produces 90-day forecast with intervals.
- Linear fallback triggers when < 90 records.
- Evaluation metrics (MAE, RMSE, MAPE) are computed on holdout.
- Method label is "prophet" or "linear_fallback" as appropriate.

---

### Task 4.4 — Forecast API Route and Frontend Charts

**ID:** T4.4
**Status:** NOT STARTED
**Objective:** Wire forecast to API and add forecast/anomaly charts to frontend.

**Files to create:**
```
backend/app/services/forecast_service.py
backend/app/api/v1/forecasts.py
backend/tests/test_api/test_forecast_routes.py
frontend/src/api/forecasts.ts
frontend/src/api/anomalies.ts
frontend/src/hooks/useForecasts.ts
frontend/src/hooks/useAnomalies.ts
frontend/src/components/charts/ForecastChart.tsx
frontend/src/components/charts/AnomalyChart.tsx
```

---

## Phase 5 — Frontend Completion and Integration

### Task 5.1 — UI Polish and Responsiveness

**ID:** T5.1
**Status:** NOT STARTED
**Objective:** Ensure all pages match the dark theme design, are responsive, and handle all states.

**Scope:** No new functionality. UI polish only.

**Acceptance criteria:**
- All pages render correctly at 1280×800, 1440×900, and 1920×1080.
- Loading states use consistent skeleton/spinner pattern.
- Error states have retry buttons.
- Empty states have helpful messages.
- Tooltip component works on all charts.

---

## Phase 6 — Testing, Dockerization and Deployment

### Task 6.1 — Backend Test Coverage

**ID:** T6.1
**Status:** NOT STARTED
**Objective:** Reach 80% coverage target. Fill gaps in existing tests.

---

### Task 6.2 — Frontend Test Coverage

**ID:** T6.2
**Status:** NOT STARTED
**Objective:** All key components have tests. Estimator form validation is fully tested.

---

### Task 6.3 — Docker and Docker Compose

**ID:** T6.3
**Status:** NOT STARTED
**Objective:** `docker-compose up --build` starts the full application.

**Files to create:**
```
backend/Dockerfile
frontend/Dockerfile
frontend/nginx.conf
docker-compose.yml
```

**Acceptance criteria:**
- `docker-compose up --build` completes without error.
- Frontend accessible at `http://localhost:3000`.
- Backend accessible at `http://localhost:8000`.
- Health check endpoint returns healthy.
- Synthetic data is generated during Docker build.

---

### Task 6.4 — README and Final Documentation

**ID:** T6.4
**Status:** NOT STARTED
**Objective:** README is complete, accurate, and usable by a new developer in 10 minutes.

---

## Critical Path

```
T1.1 → T1.2 → T1.3 → T1.4    (foundation — must complete in order)
T1.4 → T2.1 → T2.2 → T2.3 → T2.4 → T2.5 → T2.6 → T2.7
T2.6 → T3.1 → T3.2 → T3.3 → T3.4
T1.4 → T4.1 → T4.2
T1.4 → T4.3 → T4.4
T2.7 + T3.4 + T4.4 → T5.1
T5.1 → T6.1 → T6.2 → T6.3 → T6.4
```

T1.5 (frontend scaffold) can run in parallel with T1.3 and T1.4.
T3.1–T3.4 can run in parallel with T4.1–T4.4 after T1.4 is complete.
