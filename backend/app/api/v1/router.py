"""
API v1 router aggregator.

Registers all v1 route modules under the /api/v1 prefix.
Adding a new domain router requires only one line here.

Future routers to register (added in later phases):
    from app.api.v1 import anomalies, forecasts
"""

from fastapi import APIRouter

from app.api.v1 import dashboard, estimator, health, optimizer

# Main v1 router — mounted at /api/v1 in app/main.py
v1_router = APIRouter()

# Health check — available from Phase 1
v1_router.include_router(health.router)

# Cloud Cost Optimizer — available from Phase 2 (T2.1)
v1_router.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])
v1_router.include_router(optimizer.router, prefix="/optimizer", tags=["Optimizer"])

# Infrastructure Cost Estimator — available from Phase 3 (T3.1)
v1_router.include_router(estimator.router, prefix="/estimator", tags=["Estimator"])

# Domain routers for later phases are registered here as they are implemented.
