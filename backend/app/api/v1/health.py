"""
Health check endpoint.

GET /api/v1/health

Returns the application status and a summary of which data sources are
accessible. Used by Docker health checks, load balancers, and monitoring.

In Phase 1 the response is minimal — just status and version.
Phase 1.3+ will add dataset availability once repositories are implemented.
"""

import logging
from typing import Any

from fastapi import APIRouter

from app.config.settings import get_settings
from app.schemas.common import success_response

logger = logging.getLogger(__name__)

router = APIRouter()

# Application version — bump this when releasing a new version.
APP_VERSION = "1.0.0"


@router.get(
    "/health",
    summary="Health check",
    description=(
        "Returns the application status and configuration summary. "
        "A 200 response confirms the API is running and configuration loaded correctly."
    ),
    tags=["Health"],
)
def health_check() -> dict[str, Any]:
    """Check that the application is running and configuration is loaded.

    Returns:
        Standard API envelope with status, version, and data source information.
    """
    settings = get_settings()

    logger.debug("Health check requested.")

    health_data = {
        "status": "healthy",
        "version": APP_VERSION,
        "environment": settings.app_env,
        "data_source": settings.data_source,
    }

    return success_response(data=health_data, data_source=settings.data_source)
