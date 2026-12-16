# DECISIONS.md — Architecture Decision Records

Each record documents a technical decision, the alternatives considered, and the rationale.
Agents must not change these decisions without an explicit instruction from the project owner.

---

## ADR-001: TypeScript over plain JavaScript for the frontend

**Status:** Accepted
**Date:** Phase 0

**Decision:** Use TypeScript with strict mode enabled for all frontend code.

**Alternatives considered:**
- Plain JavaScript — simpler setup but no compile-time type safety.
- TypeScript — stricter, catches API shape mismatches at build time.

**Rationale:**
The frontend consumes structured API responses with financial data. Type mismatches between API
responses and UI components cause subtle bugs that are hard to trace. TypeScript's strict mode
catches these at compile time. For a portfolio project, TypeScript also signals production-grade
engineering judgment. The added setup cost (tsconfig, type definitions) is minimal in a Vite project.

**Consequences:** All frontend files use `.tsx` or `.ts`. Third-party packages without type
definitions must include `@types/` packages or have local declaration files.

---

## ADR-002: Tailwind CSS over CSS Modules or plain CSS

**Status:** Accepted
**Date:** Phase 0

**Decision:** Use Tailwind CSS for all styling.

**Alternatives considered:**
- Plain CSS — full control, no build dependency, but verbose and hard to keep consistent.
- CSS Modules — good scoping, but requires separate files and class name management.
- Styled Components — runtime CSS-in-JS, adds bundle weight, hydration complexity.
- Tailwind CSS — utility-first, design token consistency enforced by the config, minimal custom CSS needed.

**Rationale:**
The UI requires a consistent dark theme, a defined color palette, and responsive card layouts.
Tailwind enforces these through a central config file. The result is a consistent design system
without a large custom CSS codebase. The dark theme is handled with Tailwind's `dark:` variant
and a `class` strategy on the root element. For a FinOps dashboard this removes significant
styling complexity.

**Consequences:** `tailwind.config.ts` defines the custom color palette (primary blues, success
greens, warning ambers, danger reds). No inline `style` attributes for layout or color — all
styling uses Tailwind utility classes.

---

## ADR-003: Single FastAPI application, not microservices

**Status:** Accepted
**Date:** Phase 0

**Decision:** The backend is one FastAPI application with internal module separation.

**Alternatives considered:**
- Microservices (separate services for optimizer, estimator, ML) — independent scaling but
  extreme operational overhead for a portfolio project.
- Monolithic Flask app — simpler but no async support, weaker validation, no auto docs.
- FastAPI monolith with internal modules — async support, Pydantic validation, OpenAPI docs,
  still allows logical separation without operational complexity.

**Rationale:**
The project does not have scaling requirements that justify microservices. The added complexity
(inter-service communication, separate deployments, distributed tracing) would obscure the
actual FinOps logic and make the project harder to run. A well-structured FastAPI monolith
with clear internal module boundaries provides the same logical separation with none of the
operational overhead. The structure is designed so individual modules can be extracted later
if needed.

**Consequences:** One `uvicorn` process serves all endpoints. Routers are organized by domain.
Internal services communicate through direct Python function calls, not HTTP.

---

## ADR-004: Prophet for time-series forecasting

**Status:** Accepted
**Date:** Phase 0

**Decision:** Use Facebook Prophet for cost forecasting.

**Alternatives considered:**
- ARIMA/SARIMA (statsmodels) — powerful but requires manual stationarity checks, complex
  hyperparameter tuning, and handles seasonality less gracefully.
- Exponential Smoothing (Holt-Winters) — simpler, good for seasonal data, but less expressive.
- Prophet — handles multiple seasonalities, missing data, and outliers well; produces
  prediction intervals; minimal configuration required; well-suited for monthly billing data.
- Simple linear regression — appropriate only for monotonically trending data without seasonality.

**Rationale:**
Cloud billing data typically has weekly and monthly seasonality, occasional spikes, and
holiday effects. Prophet handles all of these without manual tuning. It produces interpretable
components (trend, seasonality, holiday effects) and uncertainty intervals. For a portfolio
project, Prophet's explainability is a significant advantage.

**Fallback:** When fewer than 90 days of daily history (or fewer than 3 months of monthly history)
are available, the system falls back to a simple linear trend projection and labels the forecast
`"method": "linear_fallback"`.

**Consequences:** Prophet must be installed in the backend environment. Prophet's dependency on
`pystan` or `cmdstanpy` must be managed carefully in Docker.

---

## ADR-005: Isolation Forest for anomaly detection

**Status:** Accepted
**Date:** Phase 0

**Decision:** Use Scikit-learn's Isolation Forest for cost anomaly detection.

**Alternatives considered:**
- Z-score / standard deviation threshold — simple but assumes Gaussian distribution; cloud
  costs are often skewed and have seasonal patterns.
- IQR (interquartile range) fencing — robust to skew but insensitive to context (service,
  time of month).
- Local Outlier Factor — good for density-based anomalies but slower and less interpretable.
- Isolation Forest — fast, works well on high-dimensional data, produces anomaly scores,
  does not assume a distribution, handles seasonal patterns better than pure statistical methods.
- LSTM Autoencoder — high accuracy but requires far more data and training time than
  synthetic monthly records justify.

**Rationale:**
Isolation Forest is well-understood, available in scikit-learn, and produces an anomaly score
that can be threshold-adjusted. It works on the feature space (service, amount, day of month,
rolling average delta), which captures context a pure statistical method misses. It is
explainable enough for a portfolio project.

**Consequences:** Anomaly detection requires a training step on historical data. The trained
model is serialized to `backend/ml/models/anomaly_detector.pkl`. The model is re-trained
whenever new data is loaded. Anomaly scores are normalized to a 0–1 range; the threshold is
configurable in `backend/config/thresholds.py`.

---

## ADR-006: Repository pattern for data access

**Status:** Accepted
**Date:** Phase 0

**Decision:** All data access goes through repository classes in `backend/data/repositories/`.

**Alternatives considered:**
- Direct file reads in service functions — fast to write, creates tight coupling, impossible
  to swap data sources without touching every service.
- ORM with SQLite — provides relational integrity, but adds a migration layer for what starts
  as JSON files, and future AWS integration would bypass the ORM anyway.
- Repository pattern — a consistent interface over the data source, allowing the backing
  store (JSON files today, AWS SDK calls tomorrow) to be swapped without changing business logic.

**Rationale:**
The project requirement explicitly asks for a data abstraction layer for future AWS integration.
The repository pattern is the standard solution. Each repository exposes a typed interface.
The concrete implementation reads from JSON files. When AWS integration is added, a new concrete
implementation is registered; no service or engine code changes.

**Consequences:** Every new data source requires a repository class. Services import repositories,
not data files. Repository interfaces are defined with Python abstract base classes in
`backend/data/repositories/base.py`.

---

## ADR-007: Pricing catalog as versioned JSON files

**Status:** Accepted
**Date:** Phase 0

**Decision:** Store all pricing data in structured JSON files in `backend/data/pricing/`.

**Alternatives considered:**
- Hardcoded constants in engine files — fast initially, unmaintainable, cannot be versioned.
- Database table — overkill for static pricing data that rarely changes.
- AWS Pricing API — requires AWS credentials and internet access; violates the no-paid-API constraint.
- Versioned JSON catalog — readable, diffable, versionable in Git, loadable by a PricingCatalogRepository.

**Rationale:**
Pricing data needs to be updateable without code changes. A JSON catalog loaded through the
repository pattern satisfies both constraints: no scattered constants, and no dependency on
external APIs. Each catalog file is versioned (`version` field, `effective_date` field).
Every estimate response records the catalog version used so estimates can be reproduced.

**Consequences:** `backend/data/pricing/` contains one JSON file per service category.
The `PricingCatalogRepository` loads and validates these files on startup. Pricing versions
are included in all estimation API responses.

---

## ADR-008: Deterministic synthetic data generation

**Status:** Accepted
**Date:** Phase 0

**Decision:** The synthetic data generator uses a fixed seed and produces the same output on every run.

**Rationale:**
Random data produces meaningless recommendations (a spike that is "anomalous" in one run
may not be in another). The generator seeds NumPy's random number generator with a configurable
value (default: `42`). Spending patterns include deliberate anomalies, deliberate idle resources,
deliberate underutilized resources, and deliberate seasonal patterns so that every ML and
analysis module has meaningful data to work with.

**Consequences:** `backend/data/generators/synthetic_generator.py` accepts a `seed` parameter.
The default dataset is generated once and stored in `backend/data/datasets/`. Regenerating
with the same seed produces identical files.

---

## ADR-009: Vitest + React Testing Library for frontend testing

**Status:** Accepted
**Date:** Phase 0

**Decision:** Use Vitest and React Testing Library for frontend unit and component tests.

**Alternatives considered:**
- Jest + React Testing Library — industry standard, but requires additional configuration to
  work with Vite's ESM-based bundling.
- Vitest + React Testing Library — purpose-built for Vite projects, shares Vite's config,
  near-identical API to Jest, faster cold start.
- Cypress (component mode) — good for integration tests, heavy for unit/component testing.
- Playwright — excellent for E2E but not for component unit tests.

**Rationale:**
Vitest is the natural testing companion for Vite. It reuses the Vite config, supports ESM
natively, and has an API compatible with Jest so examples and documentation transfer directly.
React Testing Library ensures tests interact with components the way users do, not through
implementation details.

**Consequences:** `frontend/vitest.config.ts` configures the test environment. Test files are
colocated with components in `__tests__` directories or use `.test.tsx` suffix.

---

## ADR-010: Docker Compose for local development and deployment

**Status:** Accepted
**Date:** Phase 0

**Decision:** Use Docker Compose to orchestrate frontend and backend containers.

**Rationale:**
A single `docker-compose.yml` at the repository root lets any reviewer clone and run the
entire project with one command. It enforces consistent environments across machines. No
AWS infrastructure is required. For portfolio purposes, this demonstrates deployment
awareness without overengineering.

**Consequences:** `backend/Dockerfile` and `frontend/Dockerfile` are written for production
builds. A `docker-compose.yml` at the root mounts volumes for local development and uses
environment variable substitution for configuration. No Kubernetes or ECS configuration is
included at this stage.
