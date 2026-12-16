# CloudPilot AI

**Cloud Cost Optimization and Infrastructure Cost Intelligence Platform**

> ⚠ **This application runs on synthetic data only.** It is not connected to any real AWS account.
> All cost figures are illustrative for demonstration purposes.

---

## What It Does

CloudPilot AI has two integrated products:

**Cloud Cost Optimizer** — Analyzes cloud spending, detects idle and underutilized resources,
flags unusual cost spikes, forecasts future expenditure, and delivers prioritized recommendations
with estimated savings.

**Infrastructure Cost Estimator** — Compares alternative infrastructure architectures (AWS Lambda
vs Amazon EC2) on estimated monthly and annual cost, accounting for workload assumptions,
supporting infrastructure, migration costs, and break-even period.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18, TypeScript, Vite, Tailwind CSS, Recharts |
| Backend | Python 3.11, FastAPI, Pydantic |
| Data Processing | Pandas, NumPy |
| Forecasting | Prophet |
| Anomaly Detection | Scikit-learn (Isolation Forest) |
| Testing | Pytest, Vitest, React Testing Library |
| Deployment | Docker, Docker Compose |

---

## Quick Start

### With Docker (recommended)

```bash
git clone <repository-url>
cd cloudsense_ai
docker-compose up --build
```

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Without Docker

```bash
# Backend
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
python -m data.generators.synthetic_generator
uvicorn app.main:app --reload --port 8000

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

---

## Project Structure

```
cloudsense_ai/
├── backend/          # FastAPI application
├── frontend/         # React + Vite application
├── docs/             # Architecture and design documentation
├── AGENTS.md         # AI agent operating instructions
├── ARCHITECTURE.md   # Technical architecture
├── DECISIONS.md      # Architecture decision records
└── TASKS.md          # Implementation task tracker
```

---

## Features

### Cloud Cost Optimizer
- 📊 Total spend dashboard with month-over-month comparison
- 🔍 Service-wise cost breakdown
- 💡 Idle resource detection
- ⚠️ Underutilized resource detection
- 📈 12-month spending trend
- 🤖 ML-powered anomaly detection
- 🔮 Cost forecasting with prediction intervals
- 📋 Prioritized recommendations with savings estimates

### Infrastructure Cost Estimator
- 🧮 AWS Lambda vs EC2 cost comparison
- 📝 Workload assumption inputs
- 💰 Monthly and annual cost breakdown
- 📉 Break-even analysis
- 📖 Transparent formulas and assumptions
- 🏷️ Pricing catalog version tracking

---

## Development Status

| Phase | Description | Status |
|---|---|---|
| Phase 0 | Architecture and specification | ✅ Complete |
| Phase 1 | Foundation and synthetic data | ⬜ Not started |
| Phase 2 | Cloud Cost Optimizer | ⬜ Not started |
| Phase 3 | Infrastructure Cost Estimator | ⬜ Not started |
| Phase 4 | Machine Learning integration | ⬜ Not started |
| Phase 5 | Frontend completion | ⬜ Not started |
| Phase 6 | Testing and Docker | ⬜ Not started |

---

## Documentation

| Document | Description |
|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | System architecture and module design |
| [DECISIONS.md](DECISIONS.md) | Technology choices and rationale |
| [docs/REQUIREMENTS.md](docs/REQUIREMENTS.md) | Functional and non-functional requirements |
| [docs/SYSTEM_DESIGN.md](docs/SYSTEM_DESIGN.md) | Algorithm specifications |
| [docs/DATABASE_DESIGN.md](docs/DATABASE_DESIGN.md) | Data model and synthetic data design |
| [docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md) | REST API specification |
| [docs/DEVELOPMENT_ROADMAP.md](docs/DEVELOPMENT_ROADMAP.md) | Phase and task breakdown |
| [docs/TESTING_STRATEGY.md](docs/TESTING_STRATEGY.md) | Testing approach and coverage targets |
| [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) | Docker and deployment guide |

---

## Important Disclaimers

- All pricing figures are illustrative and not guaranteed AWS quotations.
- This tool does not connect to AWS or any cloud provider.
- Cost estimates should not be used for production capacity planning without verification against current AWS pricing.
- Recommendations are based on synthetic data patterns and are for demonstration purposes only.

---

## License

TBD
