# TASKS.md — CloudPilot AI Implementation Task List

**Last updated:** Phase 0 — Architecture complete
**Current phase:** Phase 1 — Project Foundation (ready to start)

For full task descriptions, acceptance criteria, and test requirements, see `docs/DEVELOPMENT_ROADMAP.md`.

---

## Phase 0 — Architecture and Project Specification

| ID | Task | Status |
|---|---|---|
| T0.1 | Write AGENTS.md | ✅ COMPLETE |
| T0.2 | Write ARCHITECTURE.md | ✅ COMPLETE |
| T0.3 | Write DECISIONS.md | ✅ COMPLETE |
| T0.4 | Write PROJECT_CONTEXT.md | ✅ COMPLETE |
| T0.5 | Write docs/REQUIREMENTS.md | ✅ COMPLETE |
| T0.6 | Write docs/SYSTEM_DESIGN.md | ✅ COMPLETE |
| T0.7 | Write docs/DATABASE_DESIGN.md | ✅ COMPLETE |
| T0.8 | Write docs/API_DOCUMENTATION.md | ✅ COMPLETE |
| T0.9 | Write docs/DEVELOPMENT_ROADMAP.md | ✅ COMPLETE |
| T0.10 | Write docs/TESTING_STRATEGY.md | ✅ COMPLETE |
| T0.11 | Write docs/DEPLOYMENT.md | ✅ COMPLETE |
| T0.12 | Write README.md | ✅ COMPLETE |
| T0.13 | Write DEVELOPMENT_LOG.md | ✅ COMPLETE |
| T0.14 | Write docs/handoffs/LATEST_HANDOFF.md | ✅ COMPLETE |
| T0.15 | Initialize Git repository and commit Phase 0 | ✅ COMPLETE |

---

## Phase 1 — Project Foundation and Synthetic Data

| ID | Task | Status | Dependencies |
|---|---|---|---|
| T1.1 | Backend project scaffold (FastAPI + health endpoint) | ⬜ NOT STARTED | None |
| T1.2 | Pricing catalog JSON files | ⬜ NOT STARTED | T1.1 |
| T1.3 | Data repository layer (abstract + JSON concrete) | ⬜ NOT STARTED | T1.2 |
| T1.4 | Synthetic data generator | ⬜ NOT STARTED | T1.3 |
| T1.5 | Frontend project scaffold (React + Vite + Tailwind) | ⬜ NOT STARTED | None |

---

## Phase 2 — Cloud Cost Optimizer

| ID | Task | Status | Dependencies |
|---|---|---|---|
| T2.1 | Domain Pydantic schemas | ⬜ NOT STARTED | T1.1 |
| T2.2 | Cost aggregation engine | ⬜ NOT STARTED | T2.1 |
| T2.3 | Idle and underutilization detectors | ⬜ NOT STARTED | T2.1 |
| T2.4 | Spike detector | ⬜ NOT STARTED | T2.1 |
| T2.5 | Savings calculator and recommendation prioritizer | ⬜ NOT STARTED | T2.3, T2.4 |
| T2.6 | Optimizer services and API routes | ⬜ NOT STARTED | T2.2, T2.5 |
| T2.7 | Optimizer frontend (Overview + Optimization pages) | ⬜ NOT STARTED | T2.6, T1.5 |

---

## Phase 3 — Infrastructure Cost Estimator

| ID | Task | Status | Dependencies |
|---|---|---|---|
| T3.1 | Pricing engine and estimator base class | ⬜ NOT STARTED | T1.3 |
| T3.2 | Lambda and EC2 estimators | ⬜ NOT STARTED | T3.1 |
| T3.3 | Comparison engine, service, and API routes | ⬜ NOT STARTED | T3.2 |
| T3.4 | Estimator frontend | ⬜ NOT STARTED | T3.3, T1.5 |

---

## Phase 4 — Machine Learning Integration

| ID | Task | Status | Dependencies |
|---|---|---|---|
| T4.1 | Anomaly detection training pipeline | ⬜ NOT STARTED | T1.4 |
| T4.2 | Anomaly API route | ⬜ NOT STARTED | T4.1 |
| T4.3 | Forecasting pipeline (Prophet + linear fallback) | ⬜ NOT STARTED | T1.4 |
| T4.4 | Forecast API route and frontend charts | ⬜ NOT STARTED | T4.3, T2.7 |

---

## Phase 5 — Frontend Completion

| ID | Task | Status | Dependencies |
|---|---|---|---|
| T5.1 | UI polish, responsiveness, all states | ⬜ NOT STARTED | T2.7, T3.4, T4.4 |

---

## Phase 6 — Testing, Dockerization and Deployment

| ID | Task | Status | Dependencies |
|---|---|---|---|
| T6.1 | Backend test coverage to 80% | ⬜ NOT STARTED | All Phase 2–4 tasks |
| T6.2 | Frontend test coverage | ⬜ NOT STARTED | T5.1 |
| T6.3 | Docker and Docker Compose | ⬜ NOT STARTED | T6.1, T6.2 |
| T6.4 | README and final documentation | ⬜ NOT STARTED | T6.3 |

---

## Notes for Agents

- Always check this file before starting work.
- Mark your task IN PROGRESS before writing code.
- Mark your task COMPLETE only after all acceptance criteria and tests pass.
- If blocked, mark BLOCKED and explain in DEVELOPMENT_LOG.md.
- Do not start a task whose dependencies are not COMPLETE.
