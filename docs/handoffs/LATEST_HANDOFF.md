# LATEST_HANDOFF.md — CloudPilot AI

**Handoff date:** Phase 0 complete
**From:** Phase 0 Architecture Agent
**To:** Phase 1 Implementation Agent
**Branch:** `phase/0-architecture`

---

## Current State

Phase 0 is complete. The repository contains only documentation — no application code exists.

All architecture decisions have been made and recorded. All implementation tasks have been
specified with acceptance criteria and test requirements.

The repository is ready for Phase 1 implementation to begin.

---

## What Was Done in Phase 0

15 documentation files were created covering:

- Agent operating instructions (AGENTS.md)
- System architecture with complete folder structure (ARCHITECTURE.md)
- 10 architecture decision records (DECISIONS.md)
- Project context and terminology (PROJECT_CONTEXT.md)
- 36 functional requirements (docs/REQUIREMENTS.md)
- Algorithm specifications for all engines (docs/SYSTEM_DESIGN.md)
- Complete data model with synthetic data strategy (docs/DATABASE_DESIGN.md)
- 15-endpoint REST API specification (docs/API_DOCUMENTATION.md)
- 23-task implementation roadmap across 6 phases (docs/DEVELOPMENT_ROADMAP.md)
- Testing strategy with named test cases (docs/TESTING_STRATEGY.md)
- Docker deployment instructions (docs/DEPLOYMENT.md)
- Task tracker (TASKS.md)
- Running development log (DEVELOPMENT_LOG.md)
- Public README (README.md)

---

## What You Must Do First

Before writing a single line of code:

1. Read `AGENTS.md` — mandatory.
2. Read `ARCHITECTURE.md` — understand the full structure.
3. Read `DECISIONS.md` — understand all technology decisions.
4. Read `docs/DEVELOPMENT_ROADMAP.md` — understand Phase 1 tasks in detail.
5. Read `docs/DATABASE_DESIGN.md` — understand the data model before building the generator.

---

## Phase 1 Tasks (in order)

| Task | Description |
|---|---|
| **T1.1** | Backend project scaffold — FastAPI, settings, health endpoint |
| **T1.2** | Pricing catalog JSON files |
| **T1.3** | Data repository layer — abstract interfaces + JSON implementations |
| **T1.4** | Synthetic data generator — produces the full dataset with deliberate patterns |
| **T1.5** | Frontend scaffold — React, Vite, TypeScript, Tailwind, routing (can run after T1.1) |

Start with T1.1. T1.5 can run in parallel with T1.3–T1.4.

---

## Key Decisions to Respect

1. **No application code yet exists.** You are starting from zero — do not search for existing implementations.
2. **TypeScript strict mode** in the frontend.
3. **Tailwind CSS** for all styling — no inline styles, no CSS modules.
4. **Repository pattern** for all data access — no direct file reads in engines or services.
5. **No hardcoded pricing or thresholds** — pricing goes in JSON catalogs, thresholds go in `config/thresholds.py`.
6. **Deterministic synthetic data** — always use `seed=42` as the default.
7. **Synthetic data badge** must be visible on every page.
8. **Data source label** `"data_source": "synthetic"` must appear in every API response.

---

## Technical Risks to Watch

| Risk | Mitigation |
|---|---|
| Prophet Docker build time | Cache pip layer; noted in DEPLOYMENT.md |
| Prophet on ARM (M1/M2) | Use `--platform linux/amd64` flag |
| Synthetic data quality | Generator tests explicitly verify idle/underutil patterns exist |
| Repository pattern boilerplate | Keep interfaces thin — only methods that engines actually need |

---

## File Naming Reminders

- Python files: `snake_case.py`
- TypeScript component files: `PascalCase.tsx`
- TypeScript utility files: `camelCase.ts`
- Test files: `test_*.py` (backend), `*.test.tsx` (frontend)

---

## Branch Strategy for Phase 1

Create: `phase/1-foundation`
Or per task: `feat/t1.1-backend-scaffold`

Merge to `main` only when Phase 1 is fully complete and all tests pass.

---

## Questions That Remain Open (TBD)

1. Prophet vs cmdstanpy backend for Docker image size optimization — TBD in T6.3.
2. Whether to add TanStack Query for frontend API caching — TBD in T5.1 based on complexity.
3. Whether `s3_pricing.json` and `rds_pricing.json` need full estimation support in v1 (optimizer only uses them for cost display, not estimation).

---

## Success Criteria for Phase 1

By the end of Phase 1:
- `uvicorn app.main:app --reload` starts and health check returns 200.
- All pricing catalog files validate without error.
- Repository layer loads all datasets.
- Synthetic generator produces valid, internally consistent data with all required patterns.
- `npm run dev` starts and all three routes render.
- All specified tests pass.
- No application code outside the Phase 1 task scope has been written.
