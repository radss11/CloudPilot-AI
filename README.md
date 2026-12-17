# CloudPilot AI

**Cloud Cost Optimization and Infrastructure Cost Estimation Platform**

> ⚠ **Synthetic data only.** Not connected to any real AWS account.
> All cost figures are illustrative demo values.

---

## What It Does

**Cloud Cost Optimizer** — Analyzes a synthetic cloud spending dataset to show spending
trends, flag cost inefficiencies, detect unusual cost spikes, and suggest optimizations.

**Infrastructure Cost Estimator** — Compares AWS Lambda vs EC2 on estimated monthly and
annual cost, given user-supplied workload parameters. Shows assumptions, cost breakdown,
and break-even calculation.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18 + TypeScript + Vite |
| Styling | Tailwind CSS |
| Charts | Recharts |
| Backend | Python 3.11 + FastAPI |
| Data | Static JSON files |
| Testing | pytest + Vitest + React Testing Library |

---

## Quick Start (local)

```bash
# Backend
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --port 8000

# Frontend (new terminal, once implemented)
cd frontend
npm install
npm run dev
```

API docs: http://localhost:8000/docs
Health check: http://localhost:8000/api/v1/health

---

## Project Status

| Phase | Description | Status |
|---|---|---|
| Phase 1 | Foundation (backend scaffold + data files + frontend scaffold) | ✅ Complete |
| Phase 2 | Cloud Cost Optimizer (backend + dashboard UI) | ✅ Complete |
| Phase 3 | Infrastructure Cost Estimator | ⬜ Next (T3.1) |
| Phase 4 | ML (anomaly detection + forecasting) | ⬜ Deferred |
| Phase 5 | Polish, testing, Docker | ⬜ Not started |

---

## Key Design Decisions

- No paid AWS account required. No live pricing API.
- All pricing values are **illustrative demo values** — not official AWS prices.
- Pricing covers: EC2 (5 types), Lambda (3–4 configs), S3 (6 storage classes), RDS (3 configs).
- Region: `ap-south-1`. Currency: USD.
- Simple JSON data loading — no ORM, no abstract repository layer.
- Architecture decisions recorded in `DECISIONS.md`.

---

## Disclaimers

Pricing estimates are illustrative only and are not guaranteed AWS quotations.
Verify current pricing at [aws.amazon.com/pricing](https://aws.amazon.com/pricing).
