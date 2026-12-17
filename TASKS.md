# TASKS.md — CloudPilot AI

**Last updated:** T3.2 complete
**Current phase:** Phase 3 COMPLETE (Phase 4 deferred; Phase 5 polish/testing/Docker next)

**Verified backend test total:** 236 passed (25 T1.1 + 50 T1.2 + 50 T1.3 + 64 T2.1 + 47 T3.1).
**Verified frontend test total (T1.4 + T2.2 + T3.2):** 46 passed across 9 files.

---

## Phase 1 — Foundation

| ID | Task | Status |
|---|---|---|
| T1.1 | Backend scaffold (FastAPI + health endpoint + settings) | ✅ COMPLETE |
| T1.2 | Pricing catalog JSON files (5 EC2 types, 4 Lambda configs, 6 S3 classes, 3 RDS configs) | ✅ COMPLETE |
| T1.3 | Synthetic dataset (1 account, 7 resources, 90 days, 630 billing / 450 utilization records) + 6-function JSON loader | ✅ COMPLETE |
| T1.4 | Frontend scaffold (React + Vite + TypeScript + Tailwind, routing, 3 placeholder pages, synthetic-data badge) | ✅ COMPLETE |

---

## Phase 2 — Cloud Cost Optimizer

| ID | Task | Status |
|---|---|---|
| T2.1 | Cost analysis service + API routes (dashboard + optimizer) | ✅ COMPLETE |
| T2.2 | Extend existing frontend: Overview + Optimization pages (build on T1.4 scaffold) | ✅ COMPLETE |

---

## Phase 3 — Infrastructure Cost Estimator

| ID | Task | Status |
|---|---|---|
| T3.1 | Estimator service + API routes | ✅ COMPLETE |
| T3.2 | Extend existing frontend: Estimator page (build on T1.4 scaffold) | ✅ COMPLETE |

---

## Phase 4 — ML (Deferred — Evaluate Before Starting)

| ID | Task | Status |
|---|---|---|
| T4.1 | Anomaly detection (evaluate if justified over spike detector) | ⬜ DEFERRED |
| T4.2 | Forecasting (evaluate if justified over linear trend) | ⬜ DEFERRED |

---

## Phase 5 — Polish, Testing, Docker

| ID | Task | Status |
|---|---|---|
| T5.1 | UI polish and responsive layout | ⬜ NOT STARTED |
| T5.2 | Fill test coverage gaps | ⬜ NOT STARTED |
| T5.3 | Dockerfiles and docker-compose.yml | ⬜ NOT STARTED |
| T5.4 | Final README and documentation review | ⬜ NOT STARTED |

---

## Rules

- Mark IN PROGRESS before starting. Mark COMPLETE only when tests pass.
- Do not start a task whose dependencies are incomplete.
- If blocked, record the reason in DEVELOPMENT_LOG.md.
