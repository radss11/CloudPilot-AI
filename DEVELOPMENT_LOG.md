# DEVELOPMENT_LOG.md — CloudPilot AI

## 2026 — Phase 3: T3.2 — Estimator Frontend COMPLETE

**Branch:** `main`
**Status:** ✅ T3.2 COMPLETE — Phase 3 finished.

**Work completed (on top of existing working-tree T3.2 files):**
- `frontend/src/api/client.test.ts` — fixed `mockResolvedValue(errorResponse(..., 422))` argument placement (resolved TS2554).
- `frontend/src/pages/EstimatorPage.test.tsx` — removed unused `idPrefix` parameter on `fillValidEc2Draft` (resolved TS6133); added test coverage for negative migration-cost inline validation, `monthly_invocations` upper bound, and neutral zero-savings comparison rendering (17 tests total).
- `frontend/src/pages/EstimatorPage.tsx` — wired `migrationError` state and cleared it on edit; passed `migrationError` into `ComparisonForm` for inline feedback.
- `frontend/src/components/estimator/config.ts` — aligned `monthly_invocations` validation with backend upper bound (`<= 10_000_000_000`).
- `frontend/src/components/estimator/ComparisonResults.tsx` — suppressed `"Lower-cost alternative"` highlighting when recurring monthly costs are equal (`monthly_savings_usd === 0`).

**Verification performed:**
1. `npm run test` (Vitest) — **9 test files, 46 passed, 0 failed** (34.38s).
2. `npm run build` (`tsc --noEmit && vite build`) — **passed** (0 TypeScript errors; Vite built 659 modules in 13.77s; non-blocking >500 kB chunk-size warning from Recharts).
3. `pytest tests/ -q` (backend regression check) — **236 passed, 0 failed, 2 warnings in 4.25s**.

**Documentation updated:** `TASKS.md`, `DEVELOPMENT_LOG.md`, `README.md`, `PROJECT_CONTEXT.md`, `ARCHITECTURE.md`, `docs/DEVELOPMENT_ROADMAP.md`, `docs/handoffs/LATEST_HANDOFF.md`.

---



## 2026 — Phase 3: T3.1 — Estimator Backend COMPLETE

**Branch:** `phase/1-foundation`
**Status:** ✅ T3.1 COMPLETE. (Branch note: the task text referenced `main`; the
repository's actual branch is `phase/1-foundation` and was left unchanged.)

**Files created (5):**
- `backend/app/services/estimator_service.py` — plain-function estimator: EC2, Lambda,
  S3, RDS estimates; two-alternative comparison with savings and break-even;
  catalog-backed architecture options. Decimal arithmetic throughout; rounding to cents
  only at presentation.
- `backend/app/schemas/estimator.py` — `kind`-discriminated input union (with shared
  supporting-cost fields), `CompareRequest` (exactly two alternatives + migration cost),
  response payload models, and the illustrative-pricing disclaimer constant.
- `backend/app/api/v1/estimator.py` — routes for `/estimate`, `/compare`,
  `/architectures`; service `ValueError`s become envelope-consistent 422 responses
  with code `UNSUPPORTED_CONFIGURATION`.
- `backend/tests/test_estimator.py` — 31 service-level tests.
- `backend/tests/test_api/test_estimator.py` — 16 route tests.

**Files modified (documentation + router):**
- `backend/app/api/v1/router.py` — estimator router registered under `/estimator`.
- `TASKS.md`, `DEVELOPMENT_LOG.md` (this entry), `docs/DEVELOPMENT_ROADMAP.md`,
  `docs/API_DOCUMENTATION.md` (estimator section rewritten to the implemented contract;
  `UNSUPPORTED_CONFIGURATION` added to the error-code table), `docs/SYSTEM_DESIGN.md`
  (estimator formulas section aligned with the implemented inputs and comparison
  semantics), `ARCHITECTURE.md` (route/schema/service/test entries marked realized),
  `PROJECT_CONTEXT.md`, `README.md`, `docs/handoffs/LATEST_HANDOFF.md`.

**Calculation highlights (hand-verified against catalog values):**
- EC2 t3.medium × 2, 730 h/month, 100 GB gp3, 50 GB egress → monthly $82.49,
  annual $989.87 (compute 67.744 + storage 9.28 + transfer 5.465).
- Lambda 1M invocations, 512 MB, 200 ms → monthly $1.87, annual $22.40
  (GB-seconds 100,000 × $0.0000166667 + $0.20 requests); ms→s conversion done exactly once.
- S3 Standard 100 GB → $2.50/month; Deep Archive 1,000 GB → $2.00/month; excluded
  charges documented in assumptions.
- RDS db.t3.medium, 730 h, 50 GB gp2 → monthly $64.21, annual $770.46.
- Comparison (EC2 baseline vs Lambda target, $500 migration): savings $32.01/month,
  annual $384.06, break-even 15.62 months, target first-year with migration $522.40;
  identical alternatives and costlier targets return null break-even with
  `no_recurring_savings`.

**Verification performed:**
1. Full backend suite: **236 passed, 0 failed, 2 warnings in 2.55s**
   (189 pre-existing + 47 new: 31 service + 16 route).
2. Live smoke tests against uvicorn (temporary script, deleted afterwards): all four
   estimate kinds returned the exact amounts above with catalog-versioned pricing
   sources and the illustrative disclaimer; `/compare` returned the savings/break-even
   values above, the zero-savings case returned null break-even with
   `no_recurring_savings`; `/architectures` listed 5 EC2 types, 4 Lambda memory options,
   6 S3 classes, and 3 RDS classes; an unsupported instance type returned HTTP 422 with
   the `UNSUPPORTED_CONFIGURATION` envelope.

**Fixes during implementation:** `estimate_s3` initially read a wrong catalog key
(`storage_per_gb_month` instead of `storage_per_gb_month_usd`) — corrected after the
first suite run flagged it via KeyError; four service tests compared a returned
`Decimal` against `pytest.approx(float)`, which raises `TypeError` — the assertions now
convert the Decimal to float first.

---



## 2026 — Phase 2: T2.2 — Optimizer Frontend COMPLETE (recovery session)

**Branch:** `phase/1-foundation`
**Status:** ✅ T2.2 COMPLETE — Phase 2 finished.

**Existing implementation retained (verified before repair):** the full T2.2 pass from
the prior session was kept as-is — API client + dashboard/optimizer API modules, payload
types (Finding as a discriminated union), the generic `useApi` hook, formatting utils,
MetricCard/LoadingSpinner/ErrorState/EmptyState, both Recharts chart components,
FindingCard/RecommendationCard, the populated Overview and Optimization pages, the
Estimator placeholder, and tests for the client, charts, both pages, MetricCard, and
RecommendationCard. No files were rebuilt or replaced.

**Dependency:** `recharts@2.12.7` installed (36 packages) — the only addition; npm notes
the 2.x branch is in maintenance mode, which is acceptable for this React-18 project.

**Repairs made in this session:**

1. `src/test/setup.ts` — added a minimal no-op `ResizeObserver` mock. jsdom lacks this
   API and Recharts' ResponsiveContainer requires it; this was the cause of the two
   chart-test failures. The mock lives in the shared setup, so no test suppresses errors.
2. Loading-state assertions in both page tests changed from `getByRole('status')`
   (ambiguous — several sections legitimately show their own spinner) to
   `getAllByRole('status', { name: 'Loading' })` with a length-greater-than-zero check.
3. Error-state assertions changed from `findByRole('alert')` /
   `getByRole('button', {name: 'Retry'})` to `findAllByRole('alert')` /
   `getAllByRole('button', ...)` so independent requests cannot make the queries ambiguous.
4. The duplicate monthly-savings assertion in the OptimizationPage test now uses
   `getAllByText`, because both the finding card and the recommendation card correctly
   render that label.
5. React `act()` warnings removed by awaiting every pending request inside act-wrapped
   `findBy*` queries before each async page test ends (chart section headings on
   Overview, recommendation content on Optimization).
6. `src/pages/OptimizationPage.tsx` — removed the duplicated top-level loading spinner
   and the two summary-block ErrorState blocks. Each request now renders exactly one
   spinner and, on failure, exactly one alert with one retry button, inside its own
   section. This was a genuine UI defect surfaced by the failing test, not a test change
   to mask it.

**Verification performed:**

1. `npm run test` — **8 test files, 27 tests: 27 passed, 0 failed** (41.85s). No
   `act()` warnings and no ResizeObserver errors in the output.
2. `npm run build` — `tsc --noEmit` (strict) passed; Vite build succeeded, 650 modules
   transformed in 17.64s; JS bundle 561.98 kB (gzip 164.43 kB), CSS 9.96 kB. Vite prints
   the non-blocking >500 kB chunk-size warning caused by Recharts; deliberately left
   unaddressed per task instructions (code-splitting belongs to Phase 5 polish).

**Documentation updated:** `TASKS.md` (T2.2 COMPLETE, Phase 3 next, frontend test totals),
`docs/DEVELOPMENT_ROADMAP.md` (T2.2 section rewritten as implemented; Phase 2 complete,
Phase 3 next), `ARCHITECTURE.md` (both frontend listings updated to the realized file
set and page behaviour), `PROJECT_CONTEXT.md` (development-stage lines corrected),
`README.md` (phase status table), `DEVELOPMENT_LOG.md` (this entry), and
`docs/handoffs/LATEST_HANDOFF.md` (rewritten for T3.1).

---



## 2026 — Phase 2: T2.1 — Cost Analysis Service + API Routes COMPLETE

**Branch:** `phase/1-foundation`
**Status:** ✅ T2.1 COMPLETE.

**Files created (9):**
- `backend/app/services/__init__.py`, `backend/app/services/cost_service.py`
- `backend/app/schemas/dashboard.py`, `backend/app/schemas/optimizer.py`
- `backend/app/api/v1/dashboard.py`, `backend/app/api/v1/optimizer.py`
- `backend/tests/test_cost_analysis.py` (42 tests)
- `backend/tests/test_api/test_dashboard.py` (10 tests)
- `backend/tests/test_api/test_optimizer.py` (12 tests)

**Files modified (6 documentation + 1 code):**
- `backend/app/api/v1/router.py` — dashboard and optimizer routers registered
  under `/dashboard` and `/optimizer` prefixes.
- `TASKS.md`, `DEVELOPMENT_LOG.md` (this entry), `docs/DEVELOPMENT_ROADMAP.md`,
  `docs/API_DOCUMENTATION.md`, `docs/handoffs/LATEST_HANDOFF.md`, `ARCHITECTURE.md`.

**Behaviour implemented:** monthly and daily spend aggregation; month-over-month change
over the same day-of-month window (Sep 1–28 vs Aug 1–28); service-wise breakdown with
per-service change; underutilization detection (staging EC2 flagged, savings
`monthly` = 33.41 × 0.50 = 16.70); spike detection (EC2 event 2024-08-19/20/21 flagged,
savings `one_time` = summed excess = 9.98); recommendations with evidence, action steps,
calculation basis, and the 10.00 minimum-savings filter; separate monthly/one-time
savings totals everywhere.

**Verification performed:**
1. Full backend suite: **189 passed, 0 failed, 2 warnings in 4.09s**
   (125 pre-existing + 64 new: 42 service + 10 dashboard-route + 12 optimizer-route).
2. Live smoke test on `uvicorn` port 8099 — all five endpoints returned the standard
   envelope with `data_source: "synthetic"`; findings returned exactly the staging
   underutilization (16.70 monthly) and the EC2 spike event (9.98 one-time);
   recommendations returned only the downsizing item because the spike's one-time
   savings of 9.98 fall below the 10.00 recommendation minimum — the approved,
   transparent application of the existing threshold.

**Fix during implementation (service correctness):** spike detection initially allowed
short baselines (`SPIKE_MIN_BASELINE_DAYS`); during the first weeks of the dataset the
gradual cost-growth trend inside a tiny window produced six false spike findings early
in July. The detector now requires the complete `SPIKE_LOOKBACK_DAYS` window before
evaluating a day, using only existing threshold constants. Fixture tests were aligned
(non-degenerate ramp baselines; expected values recomputed from the fixture; one
cent-level rounding assertion made tolerance-based because 29.855 rounds differently
depending on binary representation). `SPIKE_MIN_BASELINE_DAYS` remains defined in
`thresholds.py` for potential Phase 4 use but is no longer referenced by the detector.

---



## 2026 — Phase 1: T1.4 — Frontend Scaffold COMPLETE

**Branch:** `phase/1-foundation`
**Status:** ✅ T1.4 COMPLETE — Phase 1 finished.

**Files created (17 under `frontend/`):**
- `package.json` (scripts: dev / build / test / test:watch), `tsconfig.json` (strict),
  `tsconfig.node.json`, `vite.config.ts`, `vitest.config.ts` (jsdom + setup file),
  `tailwind.config.ts`, `postcss.config.js`, `index.html`, `.env.example`, `.gitignore`
- `src/main.tsx` (BrowserRouter with v7 future flags), `src/App.tsx` (route table),
  `src/index.css`, `src/vite-env.d.ts`, `src/constants/routes.ts`
- `src/components/layout/AppShell.tsx`, `Sidebar.tsx`, `Header.tsx`
- `src/components/common/SyntheticDataBadge.tsx` + its test
- `src/pages/OverviewPage.tsx`, `OptimizationPage.tsx`, `EstimatorPage.tsx`
- `src/test/setup.ts`, `src/App.test.tsx`

**Dependencies:** runtime — react, react-dom, react-router-dom (routing required by task).
dev — vite, @vitejs/plugin-react, typescript, tailwindcss, postcss, autoprefixer,
vitest, jsdom, @testing-library/react, @testing-library/jest-dom,
@testing-library/user-event (navigation tests), @types/react, @types/react-dom.
No other libraries added; no API client, state manager, or chart library yet.

**Verification performed:**
1. `npm install` — 242 packages installed.
2. `npm run test` — **6 passed / 6** (App routing ×4, SyntheticDataBadge ×2); re-run
   after enabling React Router v7 future flags: still 6/6 with warnings gone.
3. `npm run build` — `tsc --noEmit` (strict) + Vite build succeeded; output
   `dist/assets/index-*.js` 167.58 kB, CSS 6.70 kB (Tailwind processed).

**Documentation updated:** `TASKS.md` (T1.4 COMPLETE, Phase 1 finished, frontend test
total), `docs/DEVELOPMENT_ROADMAP.md` (T1.4 section rewritten as implemented, phase
statuses), `ARCHITECTURE.md` (realized frontend tree and section; loader function list;
threshold names/values corrected to match `backend/app/config/thresholds.py`),
`docs/handoffs/LATEST_HANDOFF.md` (rewritten for T2.1).

**Notes:** `npm run dev` was not left running; it uses the same Vite config verified by
the successful production build. npm warned that esbuild's postinstall script was blocked
by the environment's allow-scripts policy; the build and tests ran correctly regardless.

---



## 2026 — Phase 1: Documentation Reconciliation (TASKS.md + DEVELOPMENT_ROADMAP.md)

**Branch:** `phase/1-foundation`
**Scope:** Documentation only — no application code changed.

- `docs/DEVELOPMENT_ROADMAP.md`: T1.2 section corrected from "IN PROGRESS" to COMPLETE
  with implemented catalog contents. T1.3 section rewritten to match the actual
  implementation (1 account, 7 resources, 90 days, 630 billing records, 450 utilization
  records, 6 public loader functions, 50 tests). T1.4 given simple acceptance criteria
  (React + Vite + TypeScript + Tailwind, routing, three placeholder pages, visible
  synthetic-data badge). T2.2/T3.2 headings reworded to extend the existing frontend
  rather than create a second one. Phase 5 tasks numbered T5.1–T5.4 to match TASKS.md.
- `TASKS.md`: task descriptions enriched with implemented counts and test totals;
  T2.2/T3.2 rows reworded to extend the existing frontend; header updated.
- Verified against repository source of truth before editing: account/resources/billing/
  utilization counts, loader function list, and pytest collection (125 tests:
  10 health + 15 settings + 50 pricing + 50 dataset).
- No frontend directory exists yet, confirming T1.4 is not started.

---



Running log of work completed. Most recent entry at the top.

---

## 2026 — Phase 1: T1.3 — Synthetic Dataset and Data Loader

### Session: T1.3 COMPLETE

**Branch:** `phase/1-foundation`
**Status:** ✅ T1.3 COMPLETE

**Files created (7):**
- `backend/data/datasets/account.json` — 1 account record (acc_demo_001, ap-south-1)
- `backend/data/datasets/resources.json` — 7 resources (2 EC2, 2 RDS, 2 S3, 1 Lambda)
- `backend/data/datasets/billing.json` — 630 daily cost records (7 resources × 90 days, 2024-07-01 to 2024-09-28), with deliberate spike on 2024-08-19/20/21 for EC2 prod (4× normal)
- `backend/data/datasets/utilization.json` — 450 daily CPU/network records (5 compute resources × 90 days), staging EC2 avg CPU = 6% (< 20% threshold)
- `backend/data/datasets/README.md` — dataset documentation
- `backend/data/loader.py` — simple loader: `load_account()`, `load_resources()`, `load_billing()`, `load_utilization()`, `load_dataset()`, `load_pricing()`, `_read_json()`
- `backend/tests/test_dataset.py` — 50 tests covering all files, loader errors, cross-file consistency, deliberate patterns

**Test results:** 125 passed, 0 failed, 2 warnings in 2.75s.

---



### Session: Scope Simplification + T1.2 — Pricing Catalog COMPLETE

**Branch:** `phase/1-foundation`
**Status:** ✅ T1.2 COMPLETE. Scope simplification applied to all documentation.

**Scope changes recorded:**
The original Phase 0 architecture was over-engineered for a portfolio project. The approved
simplified scope reduces: abstract repository pattern → simple `load_json()` helper;
20-resource seeded generator → 5–8 hand-crafted static JSON files; full EC2/Lambda coverage
→ 5 EC2 types, 4 Lambda configs, 6 S3 classes, 3 RDS configs; Docker mandatory → local-first;
ML mandatory → deferred and conditional.

**Documentation updated (12 files):**
`PROJECT_CONTEXT.md`, `ARCHITECTURE.md`, `DECISIONS.md`, `TASKS.md`,
`docs/DEVELOPMENT_ROADMAP.md`, `docs/DATABASE_DESIGN.md`, `docs/SYSTEM_DESIGN.md`,
`docs/REQUIREMENTS.md`, `docs/API_DOCUMENTATION.md`, `docs/TESTING_STRATEGY.md`,
`README.md`, `docs/handoffs/LATEST_HANDOFF.md`.

**T1.2 files created (6 files):**
- `backend/data/pricing/ec2_pricing.json` — 5 instance types (t3.micro→m5.large), ap-south-1, illustrative
- `backend/data/pricing/lambda_pricing.json` — 4 memory configs (128/512/1024/2048 MB), illustrative
- `backend/data/pricing/s3_pricing.json` — 6 storage classes, illustrative
- `backend/data/pricing/rds_pricing.json` — 3 instance configs (db.t3.micro→db.m5.large), MySQL 8.0, illustrative
- `backend/data/pricing/README.md` — catalog documentation with pricing tables
- `backend/tests/test_pricing_catalog.py` — 50 validation tests

**Test results:** 75 passed, 0 failed, 2 warnings in 1.56s.

---



### Session: T1.1 Final Review

**Agent:** T1.1 Review Agent
**Branch:** `phase/1-foundation`
**Status:** Review complete — 3 issues found and resolved, no functional regressions.

**Changes made:**

1. **`_distutils_hack` warning — fixed.**
   Root cause: `setuptools` was absent from the venv. `distutils-precedence.pth` (placed by pip) tries to import `_distutils_hack`, which is part of setuptools. Fixed by installing `setuptools` in the venv (`pip install setuptools`). Warning is now gone from all Python invocations and test output.

2. **`httpx` moved from `requirements.txt` to `requirements-dev.txt` — corrected.**
   `httpx` is not imported anywhere in `app/` (confirmed by grep). It is only used by FastAPI's TestClient in tests. It was incorrectly listed as a runtime dependency. `requirements-dev.txt` already listed it, so this was a simple removal from `requirements.txt` with no install changes needed.

3. **`requirements.txt` install-order comments improved — documentation fix.**
   Prophet requires a C++ compiler and takes 10+ minutes to install. Having it in `requirements.txt` with no guidance would cause Phase 1 developers to hit an unnecessary heavy install. Added explicit phase-sequencing comments and a compiler warning note. No packages were moved or removed — only comments added.

**Items inspected and found correct (no changes):**

- **Health endpoint response vs API spec:** The API spec's health response includes `datasets` and `ml_models` keys. The health endpoint's own docstring explicitly defers these to Phase 1.3+. This is correct progressive implementation, not a contract violation.
- **`main.py`, `settings.py`, `thresholds.py`, `schemas/common.py`:** No unnecessary complexity found. All working correctly.
- **`.gitignore`:** Correctly excludes `.venv/`, `__pycache__/`, `.env`, `.pytest_cache/`, `*.pkl`. Confirmed by git staging output showing none of those paths in staged files.
- **Git staging state:** All 21 backend files cleanly staged as `A`. No `AM` split-state files after re-staging `requirements.txt`.

**Test results after review changes:**
```
25 passed, 0 failed, 2 warnings in 0.30s
```
(The 2 remaining warnings are from starlette and anyio third-party libraries — not project code.)

**Live endpoint after review changes:**
```
GET http://localhost:8099/api/v1/health → 200 OK
{"success": true, "data": {"status": "healthy", "version": "1.0.0", ...}}
```

---



### Session: T1.1 — Backend Project Scaffold COMPLETE

**Agent:** T1.1 Implementation Agent
**Branch:** `phase/1-foundation`
**Task:** T1.1 — Backend project scaffold
**Status:** ✅ COMPLETE

**Work completed:**

**Branch created:** `phase/1-foundation` (branched from `phase/0-architecture`)

**Files created (15 files):**

1. `backend/pyproject.toml` — pytest config, ruff config, project metadata.
2. `backend/requirements.txt` — pinned runtime dependencies (fastapi, uvicorn, pydantic, pydantic-settings, pandas, numpy, scikit-learn, prophet, httpx, python-dotenv).
3. `backend/requirements-dev.txt` — dev/test dependencies (pytest, pytest-cov, pytest-asyncio, ruff).
4. `backend/.env.example` — all env vars with safe placeholder values; `.env` itself is NOT committed.
5. `backend/app/__init__.py` — package marker.
6. `backend/app/main.py` — FastAPI application factory (`create_app()`), CORS middleware, request logging middleware, global exception handlers (ValidationError → 422, Exception → 500), v1 router registration.
7. `backend/app/config/__init__.py` — package marker.
8. `backend/app/config/settings.py` — `pydantic-settings` BaseSettings with field validators for `app_env`, `data_source`, `log_level`; `cors_origins_list` property; `get_settings()` with `lru_cache`.
9. `backend/app/config/thresholds.py` — All configurable analysis thresholds with inline rationale comments (idle, underutil, spike, anomaly, recommendation).
10. `backend/app/api/__init__.py` — package marker.
11. `backend/app/api/v1/__init__.py` — package marker.
12. `backend/app/api/v1/health.py` — `GET /api/v1/health` returning standard envelope with status, version, environment, data_source.
13. `backend/app/api/v1/router.py` — Aggregates all v1 routers; future routers registered here.
14. `backend/app/schemas/__init__.py` — package marker.
15. `backend/app/schemas/common.py` — `ResponseMetadata`, `ApiError`, `ApiResponse[T]` (generic), `ApiErrorResponse`, `success_response()`, `error_response()` helpers.

**Test files created (2 files):**

16. `backend/tests/__init__.py` — package marker.
17. `backend/tests/conftest.py` — `test_settings` and `client` session-scoped fixtures using TestClient with dependency injection.
18. `backend/tests/test_api/__init__.py` — package marker.
19. `backend/tests/test_api/test_health_route.py` — 10 tests covering HTTP 200, response shape, all envelope fields, data_source, JSON content-type.
20. `backend/tests/test_settings.py` — 15 tests covering defaults, validators, computed properties, lru_cache.

**Virtual environment created:** `backend/.venv` (Python 3.11.9, not committed).

**Dependencies installed (T1.1 scope only — Prophet/pandas deferred to their phases):**
fastapi==0.111.0, uvicorn[standard]==0.29.0, pydantic==2.7.1, pydantic-settings==2.2.1, python-dotenv==1.0.1, httpx==0.27.0, pytest==8.2.0, pytest-cov==5.0.0, pytest-asyncio==0.23.6

**Verification performed:**

1. `python -c "from app.main import create_app; app = create_app()"` — app creates without errors, routes list includes `GET /api/v1/health`.
2. `python -m pytest tests/ -v` — **25 passed, 0 failed, 2 warnings in 0.27s**.
3. `uvicorn app.main:app --port 8099` started; `Invoke-RestMethod http://localhost:8099/api/v1/health` returned:
   ```json
   {"success": true, "data": {"status": "healthy", "version": "1.0.0", "environment": "development", "data_source": "synthetic"}, "metadata": {"data_source": "synthetic", "request_id": "uuid", "timestamp": "..."}}
   ```

**All T1.1 acceptance criteria satisfied:**
- ✅ `uvicorn app.main:app --reload` starts without errors.
- ✅ `GET /api/v1/health` returns `{"status": "healthy"}` (confirmed live).
- ✅ All environment variables load from `.env` with defaults.
- ✅ `pytest` runs with 25 tests passing.
- ✅ Health route test verifies HTTP 200 and JSON structure.

**Known issues:**
- `_distutils_hack` warning on every Python invocation — cosmetic, from setuptools in the venv. Does not affect functionality. Can be resolved by reinstalling setuptools: `pip install --force-reinstall setuptools`.
- Two starlette/anyio deprecation warnings in test output — from third-party libraries, not project code.
- `requirements.txt` lists Prophet, pandas, numpy, scikit-learn — not yet installed in `.venv`. Will be installed in their respective phases (T4.1 for Prophet/sklearn).

**Not done (scope boundary):**
- T1.2 (pricing catalogs) — not started.
- Backend `.env` file — not created (intentional; `.env.example` is committed instead).

---



### Session: Phase 0 Complete

**Agent:** Senior Software Architect (Phase 0 session)
**Branch:** `phase/0-architecture`
**Status:** Phase 0 COMPLETE

**Work completed:**

1. Initialized Git repository. Created branch `phase/0-architecture`.

2. Created `AGENTS.md` — Agent operating instructions governing all future sessions.

3. Created `PROJECT_CONTEXT.md` — Project identity, two-product summary, technology summary, and terminology.

4. Created `DECISIONS.md` — 10 Architecture Decision Records:
   - ADR-001: TypeScript over JavaScript
   - ADR-002: Tailwind CSS over CSS Modules
   - ADR-003: FastAPI monolith over microservices
   - ADR-004: Prophet for forecasting
   - ADR-005: Isolation Forest for anomaly detection
   - ADR-006: Repository pattern for data access
   - ADR-007: Pricing catalog as versioned JSON
   - ADR-008: Deterministic synthetic data generation
   - ADR-009: Vitest + RTL for frontend testing
   - ADR-010: Docker Compose for deployment

5. Created `ARCHITECTURE.md` — Full system architecture including:
   - System diagram showing all layers
   - Complete repository structure (all files with responsibilities)
   - Module responsibilities for 11 modules (A–K)
   - Data flow diagrams for optimizer and estimator flows
   - Configuration architecture (settings + thresholds)
   - Error handling architecture and error code taxonomy
   - Logging architecture
   - CORS configuration
   - Frontend architecture (routing, state management, theme, API client)

6. Created `docs/REQUIREMENTS.md` — 36 functional requirements, 17 non-functional requirements, 9 constraints, out-of-scope list.

7. Created `docs/SYSTEM_DESIGN.md` — Detailed algorithm specifications:
   - Service-wise cost aggregation
   - Monthly spending analysis
   - Idle resource identification (formula + thresholds + edge cases)
   - Underutilization identification
   - Cost spike identification (rolling stddev method)
   - Potential savings calculations
   - Recommendation prioritization formula
   - Lambda cost formula
   - EC2 cost formula
   - Break-even calculation
   - ML anomaly detection pipeline (features, training, inference, false-positive mitigation)
   - ML forecasting pipeline (Prophet config, linear fallback)
   - Repository interfaces
   - Pricing engine and estimator registry design

8. Created `docs/DATABASE_DESIGN.md` — Complete data model for all 7 entities:
   - Account, Resource, BillingRecord, UtilizationMetric, PricingCatalog (Lambda + EC2), EstimationScenario
   - Field specifications with types, examples, and validation rules
   - Synthetic dataset strategy (20 resources, deliberate patterns, generation formulas)

9. Created `docs/API_DOCUMENTATION.md` — Complete REST API specification:
   - 15 endpoints across 5 route groups
   - Full request/response schemas with examples
   - Validation rules and error responses
   - Standard envelope definition

10. Created `docs/DEVELOPMENT_ROADMAP.md` — 23 tasks across 6 phases with:
    - File lists per task
    - Dependencies
    - Acceptance criteria
    - Test requirements
    - Critical path analysis

11. Created `docs/TESTING_STRATEGY.md` — Comprehensive testing plan:
    - Backend pytest strategy with named test cases
    - Frontend Vitest + RTL strategy
    - ML-specific test cases
    - Coverage targets per module
    - CI requirements

12. Created `docs/DEPLOYMENT.md` — Docker Compose, local dev, Dockerfile specs, environment variables, known build considerations.

13. Created `TASKS.md` — Task tracker with all 23 implementation tasks across 6 phases.

14. Created `README.md` — Public-facing project documentation.

15. Created `docs/handoffs/LATEST_HANDOFF.md` — Handoff for Phase 1 implementation.

**Files created:** 15 documentation files. No application code written.

**Decisions made:** 10 ADRs recorded.

**Next step:** Begin Phase 1 — Task T1.1 (Backend project scaffold).

**Risks identified:**
- Prophet Docker image size (~1.2 GB) — noted in DEPLOYMENT.md.
- Prophet ARM compatibility — mitigation documented.
- Synthetic data quality — deliberate patterns must produce meaningful findings. Test coverage specified.

---

*No application code exists yet. All content above is architecture documentation only.*
