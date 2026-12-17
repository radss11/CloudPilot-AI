# TESTING_STRATEGY.md — CloudPilot AI

**Version:** 2.0 (simplified)

---

## Principles

- Test behavior, not implementation details.
- Test business logic thoroughly; skip trivial getters.
- Tests run without network access, AWS credentials, or external services.
- A failing test blocks the task — do not mark complete while tests are red.

---

## Backend (pytest)

Run from `backend/`:

```bash
python -m pytest tests/ -v
```

### Coverage targets

| Area | Target |
|---|---|
| Cost analysis logic | 80%+ |
| Estimator formulas | 90%+ (financial calculations must be verifiable) |
| API routes | Key happy path + one error case each |
| Pricing catalog loading | All files parse; required fields present |
| Settings validators | Cover all validation paths |

### Test file structure

```
backend/tests/
├── conftest.py                   # TestClient fixture
├── test_settings.py              # settings validation (exists)
├── test_pricing_catalog.py       # T1.2 — pricing file validation
├── test_cost_analysis.py         # Phase 2 — aggregation, spike, underutil
├── test_estimator.py             # Phase 3 — Lambda and EC2 formulas
└── test_api/
    ├── test_health_route.py      # exists
    ├── test_dashboard.py         # Phase 2
    ├── test_optimizer.py         # Phase 2
    └── test_estimator_route.py   # Phase 3
```

---

## Frontend (Vitest + React Testing Library)

```bash
cd frontend && npm run test:run
```

Focus on:
- Form validation logic (Estimator form).
- Key component rendering (MetricCard, SyntheticDataBadge).
- API error state handling.

---

## What Not to Test

- JSON file contents that are obvious from reading them.
- Simple pass-through functions with no logic.
- Third-party library internals.
