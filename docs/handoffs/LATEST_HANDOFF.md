# LATEST_HANDOFF.md — CloudPilot AI

**Handoff date:** T2.2 complete — Phase 2 finished
**From:** T2.2 Implementation Agent (recovery session)
**To:** T3.1 Implementation Agent
**Branch:** `phase/1-foundation`

---

## Current State

Phases 1 and 2 are **COMPLETE**:

- T1.1 backend scaffold, T1.2 pricing catalogs, T1.3 synthetic dataset + loader,
  T1.4 frontend scaffold.
- T2.1 cost analysis service + the five optimizer/dashboard endpoints.
- T2.2 Overview and Optimization dashboard pages wired to those endpoints.

**Verified test totals:** backend 189 passed / 0 failed; frontend 27 passed / 0 failed
across 8 files. Frontend production build passes strict TypeScript and Vite (bundle
561.98 kB with a non-blocking >500 kB chunk warning from Recharts — leave for Phase 5).

Nothing is committed; all work sits in the working tree (staged T1.1 files with the
expected `AM` on `backend/app/api/v1/router.py`, modified docs, untracked backend
additions and the entire `frontend/` tree).

---

## Frontend Conventions Now in Place (reuse, do not duplicate)

- API layer: `src/api/client.ts` exposes `apiGet<T>(path, params?)` using `fetch`,
  reading `VITE_API_BASE_URL` (fallback `http://localhost:8000/api/v1`), unwrapping the
  `{success, data, metadata}` envelope and throwing `ApiError` with a UI-safe message.
  Domain modules: `src/api/dashboard.ts`, `src/api/optimizer.ts`. Add
  `src/api/estimator.ts` in T3.2 — do not create a second client.
- Types: `src/types/api.ts` — payload interfaces for every endpoint; `Finding` is a
  discriminated union on `finding_type`. Extend this file with estimator payload types.
- Data fetching: the single generic `src/hooks/useApi.ts` returns
  `{data, loading, error, retry}`; pages pass stable module-level fetchers.
- Components: `components/common/` (MetricCard, LoadingSpinner, ErrorState,
  EmptyState), `components/charts/`, `components/optimizer/`. Estimator UI belongs in
  `components/estimator/`. Formatting helpers live in `src/utils/format.ts`
  (`formatUsd`, `formatSignedPercent`, `formatDateLabel`).
- Test setup: `src/test/setup.ts` includes jest-dom and a ResizeObserver mock needed by
  Recharts under jsdom. Page tests mock the `src/api/*` modules with `vi.mock` — no MSW,
  no axios.
- Savings display rule: monthly and one-time figures are always shown separately and
  never summed. Keep this rule in the estimator UI for migration/setup (one-time) versus
  recurring monthly costs.

---

## Next Task: T3.1 — Estimator Service + API Routes (Backend)

**Objective:** Implement the Infrastructure Cost Estimator backend over the existing
pricing catalogs and expose it via the API.

**Files to create:**
```
backend/app/services/estimator_service.py
backend/app/schemas/estimator.py
backend/app/api/v1/estimator.py
backend/tests/test_estimator.py
backend/tests/test_api/test_estimator.py
```
**Files to modify:** `backend/app/api/v1/router.py` (register the estimator router under
`/estimator`), plus the usual doc updates (`TASKS.md`, `DEVELOPMENT_LOG.md`,
`docs/API_DOCUMENTATION.md` estimator section, `docs/handoffs/LATEST_HANDOFF.md`,
`docs/DEVELOPMENT_ROADMAP.md`).

**Pricing catalog shape (already on disk, region ap-south-1, USD, illustrative):**
- `ec2_pricing.json`: `configurations[]` with `instance_type`, `vcpu`, `memory_gb`,
  `hourly_rate_usd`; plus `storage_gp3_per_gb_month` and `data_transfer_out_per_gb`.
- `lambda_pricing.json`: `compute_per_gb_second_usd`, `requests_per_million_usd`;
  `configurations[]` with `memory_mb` and `memory_gb` (128/512/1024/2048).
- `s3_pricing.json` and `rds_pricing.json`: available for S3 storage-class and basic RDS
  estimates; include them where the comparison needs supporting costs, keeping the scope
  small.

**Formulas (documented in `docs/SYSTEM_DESIGN.md`):**
- Lambda: `gb_seconds = requests × (duration_ms/1000) × memory_gb`;
  `compute = gb_seconds × compute_per_gb_second_usd`;
  `requests_cost = requests/1e6 × requests_per_million_usd`; monthly = sum; annual × 12.
- EC2: `compute = instance_count × hours_per_day × 30 × hourly_rate_usd`;
  `storage = storage_gb × storage_gp3_per_gb_month`; monthly = sum; annual × 12.
- Comparison: monthly difference, annual difference, and
  `break_even_months = transition_cost / monthly_savings` (null when savings = 0).

**Endpoints:**
- `POST /api/v1/estimator/compare` — request body with scenario name, workload params
  (monthly_requests, avg_duration_ms, memory_mb, ec2_instance_type, ec2_instance_count,
  ec2_hours_per_day, storage_gb, migration_cost_usd), validated with Pydantic
  (422 for unknown instance types or invalid memory sizes). Response data includes
  per-option cost breakdowns with the formulas applied, assumptions, monthly/annual
  costs, difference, break-even, catalog versions, and the illustrative-pricing
  disclaimer. Do not merge one-time migration costs with recurring monthly savings.
- `GET /api/v1/estimator/architectures` — lists the supported options and their input
  parameters, sourced from the catalogs.

**Rules:** plain functions in the service; all rates read from
`backend/data/loader.py`'s `load_pricing()`; no new thresholds; no new dependencies;
response envelope from `app/schemas/common.py` with `data_source: "synthetic"`. Tests:
formula arithmetic against hand-computed values, catalog-version/disclaimer presence,
422 validation cases, and route happy paths. All 189 backend tests must keep passing.

---

## Running Things

Backend tests: `cd backend && .venv\Scripts\python.exe -m pytest tests/ -q`
Backend server: `.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000`
Frontend tests: `cd frontend && npm run test`
Frontend build: `cd frontend && npm run build`
