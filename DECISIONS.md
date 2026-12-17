# DECISIONS.md — Architecture Decision Records

Each record documents a confirmed technical decision and its rationale.

---

## ADR-001: TypeScript for the frontend

**Decision:** Use TypeScript strict mode for all frontend code.
**Rationale:** Catches API shape mismatches at compile time. Signals production-grade
judgment in a portfolio project. Minimal setup cost with Vite.

---

## ADR-002: Tailwind CSS

**Decision:** Use Tailwind CSS for all styling.
**Rationale:** Consistent dark theme and card layouts without a large custom CSS codebase.
Theme tokens (colors, spacing) defined in `tailwind.config.ts`.

---

## ADR-003: FastAPI monolith — no microservices

**Decision:** One FastAPI application with internal module separation.
**Rationale:** No scaling requirement justifies microservices. A single process with
organized folders provides the same logical separation with far less operational overhead.

---

## ADR-004: Simple JSON data loading — no repository pattern

**Decision:** Load JSON files with a simple `load_json()` helper. No abstract repository
classes, no normalizer layer.
**Rationale:** The dataset is small and static. The original repository pattern was designed
for a future AWS SDK swap that is not in scope. Simple file loading is easier to read,
test, and explain. If AWS integration is added later, it can be introduced at that point.

---

## ADR-005: Pricing catalog as JSON files

**Decision:** All pricing lives in `backend/data/pricing/*.json`. No pricing values in
Python code.
**Rationale:** Pricing can be updated without touching application code. Files are
readable, diffable, and versionable. All values are labelled as illustrative demo values.

---

## ADR-006: Deterministic synthetic data

**Decision:** Synthetic dataset is a small set of hand-crafted static JSON files.
One account, 5–10 resources, modest spending history with deliberate patterns.
**Rationale:** A small readable dataset is easier to understand and explain than a
generated 7,000-record dataset. Deliberate patterns (one spike, one underutilized resource)
are more transparent than seeded random generation.

---

## ADR-007: Anomaly detection and forecasting are deferred

**Decision:** ML (anomaly detection, forecasting) is deferred to Phase 4 and is only
included if the simpler deterministic analysis doesn't satisfy the demonstrable use case.
**Rationale:** Isolation Forest and Prophet add significant dependency weight and
complexity. The core value of the project — cost visibility and estimation — does not
require ML. It will be evaluated after the core product works.

---

## ADR-008: Vitest + React Testing Library

**Decision:** Use Vitest and React Testing Library for frontend tests.
**Rationale:** Vitest is native to Vite, shares its config, and has a Jest-compatible API.

---

## ADR-009: Local-first, Docker optional

**Decision:** The application runs locally without Docker. Docker configuration is added
in Phase 6 after the application is working.
**Rationale:** Docker adds build complexity that slows development. Getting the application
working locally first reduces friction. Docker is valuable for portfolio demonstration but
not a development prerequisite.

---

## ADR-010: ap-south-1 region, USD, illustrative pricing

**Decision:** All pricing catalog values use `ap-south-1` region and USD currency.
Values are labelled as illustrative demo values, not official AWS prices.
**Rationale:** A single region keeps the catalog simple. ap-south-1 is a realistic region
for a South Asian portfolio project. All estimates must include a disclaimer.

---

## Decisions Removed from Original Architecture (scope reduction)

The following were in the original architecture but are removed from the approved scope:

- Abstract repository base classes and concrete JSON repository implementations.
- DataNormalizer layer.
- Synthetic data generator with seeded random generation (replaced with hand-crafted static files).
- Estimator registry pattern and `BaseEstimator` abstract class.
- Separate `findings_repository.py`.
- `structlog` structured logging (using standard `logging` module instead).
- Forecasting evaluation metrics (MAE, RMSE, MAPE) as a separate module.
- 20-resource synthetic dataset (reduced to 5–10 resources).
- Extensive EC2 instance type coverage (reduced to 5 representative types).
- All Lambda memory options (reduced to 3–4 representative configs).
