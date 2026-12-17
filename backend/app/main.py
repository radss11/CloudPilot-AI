"""
CloudPilot AI — FastAPI application factory.

This module creates and configures the FastAPI application:
  - Loads settings from environment.
  - Configures structured logging.
  - Registers CORS middleware.
  - Registers global exception handlers.
  - Mounts the v1 API router.

Entry point for uvicorn:
    uvicorn app.main:app --reload --port 8000
"""

import logging
import time
import uuid
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import v1_router
from app.config.settings import get_settings
from app.schemas.common import error_response

# ── Logging setup ──────────────────────────────────────────────────────────────

def configure_logging(log_level: str) -> None:
    """Configure root logger with a consistent format.

    Development: human-readable with timestamp and level.
    Production: same format; a future enhancement is structured JSON logging.

    Args:
        log_level: Standard Python logging level string (e.g. "INFO").
    """
    logging.basicConfig(
        level=getattr(logging, log_level, logging.INFO),
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
    )


# ── Application factory ────────────────────────────────────────────────────────

def create_app() -> FastAPI:
    """Create and configure the FastAPI application.

    Separating creation into a factory function makes the app testable:
    tests can call create_app() directly without side effects from module-level code.

    Returns:
        Configured FastAPI application instance.
    """
    settings = get_settings()
    configure_logging(settings.log_level)

    logger = logging.getLogger(__name__)
    logger.info(
        "Starting CloudPilot AI backend | env=%s | data_source=%s",
        settings.app_env,
        settings.data_source,
    )

    app = FastAPI(
        title="CloudPilot AI",
        description=(
            "Cloud Cost Optimization and Infrastructure Cost Intelligence Platform. "
            "⚠ Running on SYNTHETIC data — not connected to a real AWS account."
        ),
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    # ── CORS ───────────────────────────────────────────────────────────────────
    # Allow the React dev server and Docker frontend container.
    # In production, only the configured origins are allowed.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
    )

    # ── Request logging middleware ─────────────────────────────────────────────
    @app.middleware("http")
    async def log_requests(request: Request, call_next: Any) -> Any:
        """Log each request with method, path, status, and duration."""
        request_id = str(uuid.uuid4())
        start = time.perf_counter()

        # Attach request_id to request state so route handlers can access it.
        request.state.request_id = request_id

        response = await call_next(request)

        duration_ms = int((time.perf_counter() - start) * 1000)
        logger.info(
            "%s %s → %d | %dms | req_id=%s",
            request.method,
            request.url.path,
            response.status_code,
            duration_ms,
            request_id,
        )
        return response

    # ── Exception handlers ─────────────────────────────────────────────────────

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        """Convert Pydantic validation errors to the standard error envelope."""
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=error_response(
                code="VALIDATION_ERROR",
                message="Request validation failed.",
                detail=exc.errors(),
            ),
        )

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        """Catch-all handler: return 500 without leaking stack traces in production."""
        logger = logging.getLogger(__name__)
        logger.exception("Unhandled exception on %s %s", request.method, request.url.path)

        # In development, include the exception type to aid debugging.
        # In production, return a sanitised message only.
        message = (
            f"Internal server error: {type(exc).__name__}"
            if settings.is_development
            else "An unexpected error occurred. Please try again later."
        )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=error_response(code="INTERNAL_ERROR", message=message),
        )

    # ── Routers ────────────────────────────────────────────────────────────────
    app.include_router(v1_router, prefix=settings.api_prefix)

    logger.info("Application ready. Docs: http://localhost:8000/docs")
    return app


# Module-level app instance used by uvicorn.
app = create_app()
