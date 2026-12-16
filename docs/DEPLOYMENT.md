# DEPLOYMENT.md — CloudPilot AI

**Version:** 1.0.0

---

## 1. Local Development (Without Docker)

### Prerequisites

- Python 3.11+
- Node.js 20+
- npm 10+

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS/Linux

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Copy environment config
cp .env.example .env
# Edit .env if needed (defaults work for local dev)

# Generate synthetic datasets
python -m data.generators.synthetic_generator

# Run the development server
uvicorn app.main:app --reload --port 8000
```

API will be available at: `http://localhost:8000`
Interactive docs: `http://localhost:8000/docs`

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Copy environment config
cp .env.example .env
# VITE_API_BASE_URL=http://localhost:8000/api/v1

# Start development server
npm run dev
```

Frontend will be available at: `http://localhost:5173`

---

## 2. Docker Compose (Recommended for Demo)

### Prerequisites

- Docker Desktop (Windows/macOS) or Docker Engine + Docker Compose (Linux)

### Quick Start

```bash
# From repository root
docker-compose up --build

# To run in background
docker-compose up --build -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

Frontend: `http://localhost:3000`
Backend API: `http://localhost:8000`
Backend Docs: `http://localhost:8000/docs`

### `docker-compose.yml` Overview

```yaml
version: "3.9"

services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    environment:
      - APP_ENV=production
      - DATA_SOURCE=synthetic
      - SYNTHETIC_DATA_SEED=42
      - LOG_LEVEL=INFO
      - CORS_ORIGINS=http://localhost:3000
    volumes:
      - ./backend/data/datasets:/app/data/datasets  # Persist generated data

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
      args:
        - VITE_API_BASE_URL=http://localhost:8000/api/v1
    ports:
      - "3000:80"
    depends_on:
      - backend
```

---

## 3. Backend Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies (required for Prophet/pystan)
RUN apt-get update && apt-get install -y \
    build-essential \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Generate synthetic data on first build
RUN python -m data.generators.synthetic_generator

# Expose port
EXPOSE 8000

# Start server
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Note on Prophet:** Prophet's dependency on `pystan` or `cmdstanpy` requires a C++ compiler
at build time. The `build-essential` and `gcc` packages satisfy this. Total image size is
expected to be ~1.2 GB due to Prophet's dependencies. This is acceptable for a local demo.

**Optimization option:** If image size is a concern, use `cmdstanpy` backend for Prophet
(lighter than pystan). Documented as a TBD optimization in `DECISIONS.md`.

---

## 4. Frontend Dockerfile

```dockerfile
# Build stage
FROM node:20-alpine AS builder

WORKDIR /app

ARG VITE_API_BASE_URL=http://localhost:8000/api/v1
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL

COPY package*.json ./
RUN npm ci

COPY . .
RUN npm run build

# Production stage
FROM nginx:alpine

COPY --from=builder /app/dist /usr/share/nginx/html

# Nginx config for React Router (SPA routing)
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
```

**`nginx.conf` for SPA routing:**
```nginx
server {
    listen 80;
    server_name localhost;
    root /usr/share/nginx/html;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://backend:8000;
    }
}
```

---

## 5. Environment Variables

### Backend (`.env.example`)

```env
# Application
APP_ENV=development
LOG_LEVEL=INFO

# Data
DATA_SOURCE=synthetic
SYNTHETIC_DATA_SEED=42

# API
API_PREFIX=/api/v1
CORS_ORIGINS=http://localhost:5173,http://localhost:3000

# Future AWS integration (not used in v1)
# AWS_ACCESS_KEY_ID=
# AWS_SECRET_ACCESS_KEY=
# AWS_DEFAULT_REGION=us-east-1
# AWS_COST_EXPLORER_ACCOUNT_ID=
```

### Frontend (`.env.example`)

```env
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

---

## 6. Generating Synthetic Data

The synthetic data generator is a standalone script run before starting the application:

```bash
cd backend
python -m data.generators.synthetic_generator
# Outputs: data/datasets/accounts.json, resources.json, billing_records.json, utilization_metrics.json
```

The Docker build runs this automatically. For local development, run it once after setup.
Regenerating with the same seed produces identical files (deterministic).

To use a different seed:
```bash
python -m data.generators.synthetic_generator --seed 123
```

---

## 7. Health Check

After starting, verify the application is running:

```bash
curl http://localhost:8000/api/v1/health
```

Expected response includes `"status": "healthy"` and all datasets loaded.

---

## 8. Known Build Considerations

| Issue | Mitigation |
|---|---|
| Prophet build time | Cache pip layer in Docker. First build ~5 min. |
| Prophet image size | ~1.2 GB. Acceptable for demo; noted as optimization opportunity. |
| Prophet on ARM (M1/M2 Mac) | Use `--platform linux/amd64` flag: `docker-compose build --platform linux/amd64` |
| Node build cache | `npm ci` uses lockfile — consistent across machines. |

---

## 9. Future Deployment Considerations (Out of Scope for v1)

- AWS ECS or EKS for cloud deployment.
- AWS RDS instead of JSON files.
- CloudFront in front of frontend.
- Secrets Manager instead of `.env` files.
- GitHub Actions CI/CD pipeline.

These are not implemented in v1 but the architecture accommodates them.
