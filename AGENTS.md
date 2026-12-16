# AGENTS.md — CloudPilot AI

## Purpose

This file governs how every AI coding agent operating on this repository must behave.
All agents must read this file before taking any action.

---

## 1. Project Identity

**Project name:** CloudPilot AI
**Category:** Cloud FinOps and Infrastructure Cost Intelligence Platform
**Repository root:** `cloudsense_ai/`
**Architecture document:** `ARCHITECTURE.md`
**Task list:** `TASKS.md`
**Latest handoff:** `docs/handoffs/LATEST_HANDOFF.md`

---

## 2. Mandatory Pre-Work for Every Agent Session

Before writing a single line of code or documentation, every agent must:

1. Read `AGENTS.md` (this file).
2. Read `PROJECT_CONTEXT.md`.
3. Read `ARCHITECTURE.md`.
4. Read `TASKS.md` and identify the current task.
5. Read `docs/handoffs/LATEST_HANDOFF.md` for the most recent handoff state.
6. Read `DECISIONS.md` to understand all prior architectural decisions.
7. Read `DEVELOPMENT_LOG.md` for recent activity.

Do not skip these steps. Do not assume prior context from a conversation.

---

## 3. File and Code Conventions

### Language choices
- Backend: Python 3.11+
- Frontend: TypeScript (React + Vite)
- Styling: Tailwind CSS
- Charts: Recharts

### Code style
- Python: follow PEP 8; use type hints on all function signatures.
- TypeScript: strict mode enabled; no `any` types unless absolutely unavoidable and documented.
- Maximum line length: 100 characters.
- All functions must have docstrings (Python) or JSDoc comments (TypeScript).
- No commented-out code blocks committed to the repository.

### Naming conventions
- Python files and modules: `snake_case`
- Python classes: `PascalCase`
- TypeScript files: `PascalCase` for components, `camelCase` for utilities
- TypeScript interfaces/types: `PascalCase` with `I` prefix for interfaces (e.g. `IResource`)
- Constants: `UPPER_SNAKE_CASE`
- API route files: `snake_case`

### Imports
- Python: standard library → third-party → internal (separated by blank lines)
- TypeScript: external packages → internal absolute → internal relative

---

## 4. Architecture Constraints Every Agent Must Respect

1. **No paid AWS services required.** The application must run fully on synthetic data.
2. **No hardcoded pricing values** scattered across modules. All pricing must come from the pricing catalog at `backend/data/pricing/`.
3. **No hardcoded thresholds** scattered across modules. All configurable thresholds live in `backend/config/thresholds.py`.
4. **Data abstraction layer is mandatory.** All data access goes through `backend/data/repositories/`. No module reads JSON files directly.
5. **Synthetic data must be clearly labeled.** Every API response that contains synthetic data must include `"data_source": "synthetic"` in its metadata.
6. **No ML where deterministic math suffices.** Use ML only for anomaly detection and forecasting.
7. **No microservices.** The backend is a single FastAPI application with internal module separation.
8. **SOLID principles apply.** Each class has one responsibility. Depend on abstractions, not concrete implementations.
9. **All financial calculations must be reproducible.** Every recommendation response must include the formula or rule that produced it.
10. **Never present synthetic prices as real AWS quotations.** Every estimate must carry a disclaimer.

---

## 5. Task Execution Protocol

When an agent picks up a task from `TASKS.md`:

1. Mark the task status as `IN PROGRESS` in `TASKS.md`.
2. Record the start in `DEVELOPMENT_LOG.md`.
3. Create or modify only the files listed in the task's **Files** section.
4. Do not refactor code outside the task scope.
5. Do not add features not listed in the task.
6. Run the tests listed in the task's **Tests** section before marking complete.
7. Update `DEVELOPMENT_LOG.md` with what was done.
8. Update `docs/handoffs/LATEST_HANDOFF.md` with the current state.
9. Mark the task `COMPLETE` in `TASKS.md`.

If a task cannot be completed, mark it `BLOCKED`, record the reason in `DEVELOPMENT_LOG.md`, and stop.

---

## 6. Testing Requirements

- Every backend module must have a corresponding test file in `backend/tests/`.
- Every new Python function that contains logic (not just pass-through) must have at least one unit test.
- Tests must be runnable with `pytest` from the `backend/` directory.
- Frontend component tests must use Vitest + React Testing Library.
- Do not mark a task complete if its required tests are not passing.
- Minimum coverage target: 80% for business logic modules.

---

## 7. Documentation Update Requirements

After completing any task, the agent must update:

- `DEVELOPMENT_LOG.md` — record what changed.
- `TASKS.md` — mark task complete.
- `docs/handoffs/LATEST_HANDOFF.md` — summarize current state for the next agent.

If the task introduced a new architectural decision, also update:

- `DECISIONS.md`
- `ARCHITECTURE.md` (if the structure changed)

---

## 8. What Agents Must Never Do

- Never delete files not explicitly listed in the task.
- Never commit secrets, API keys, or credentials.
- Never hardcode AWS account IDs, real resource IDs, or real billing data.
- Never generate random data without a deterministic seed. All synthetic data generators must accept a seed parameter.
- Never claim a feature is implemented unless tests pass.
- Never modify `AGENTS.md`, `ARCHITECTURE.md`, or `DECISIONS.md` without explicit instruction.
- Never introduce a new library without recording the decision in `DECISIONS.md`.
- Never skip the pre-work reading steps.

---

## 9. Branching Strategy

- `main` — stable, tested code only.
- `phase/N-name` — one branch per development phase.
- Feature branches: `feat/task-id-short-description`.
- No direct commits to `main`.

Current branch: `phase/0-architecture`

---

## 10. Environment

All environment-specific configuration lives in `.env` files.
`.env` files are never committed. `.env.example` files are committed with all keys and placeholder values.

Backend environment file: `backend/.env`
Frontend environment file: `frontend/.env`

---

## 11. Contact and Escalation

If requirements are ambiguous, mark the task `BLOCKED` with a note in `DEVELOPMENT_LOG.md` describing the question.
Do not invent requirements. Do not assume.
