"""Estimator routes (T3.1): single estimates, comparisons, and catalog options."""

import logging

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.config.settings import get_settings
from app.schemas.common import error_response, success_response
from app.schemas.estimator import (
    AnyEstimateInput,
    ArchitecturesData,
    CompareRequest,
    ComparisonData,
    EstimateData,
)
from app.services import estimator_service

logger = logging.getLogger(__name__)

router = APIRouter()


def _unsupported_configuration(message: str) -> JSONResponse:
    """Envelope-consistent 422 for unsupported catalog configurations."""
    return JSONResponse(
        status_code=422,
        content=error_response(
            code="UNSUPPORTED_CONFIGURATION",
            message=message,
        ),
    )


@router.post("/estimate", summary="Estimate one infrastructure option", tags=["Estimator"])
def estimate(request: AnyEstimateInput) -> dict:
    """Monthly/annual recurring cost, one-time costs, breakdown, assumptions, sources."""
    settings = get_settings()
    try:
        payload = estimator_service.estimate_any(request)
    except ValueError as exc:
        logger.info("Rejected estimator request: %s", exc)
        return _unsupported_configuration(str(exc))
    data = EstimateData.model_validate(payload).model_dump()
    return success_response(data, data_source=settings.data_source)


@router.post("/compare", summary="Compare two infrastructure alternatives", tags=["Estimator"])
def compare(request: CompareRequest) -> dict:
    """Costs for both alternatives plus difference, savings, and break-even."""
    settings = get_settings()
    try:
        payload = estimator_service.compare_alternatives(
            request.alternatives, request.migration_one_time_usd
        )
    except ValueError as exc:
        logger.info("Rejected estimator comparison: %s", exc)
        return _unsupported_configuration(str(exc))
    data = ComparisonData.model_validate(payload).model_dump()
    return success_response(data, data_source=settings.data_source)


@router.get(
    "/architectures",
    summary="Supported estimator inputs and rates",
    tags=["Estimator"],
)
def architectures() -> dict:
    """Catalog-backed option lists (instance types, memory sizes, storage classes, etc.)."""
    settings = get_settings()
    payload = estimator_service.get_architecture_options()
    data = ArchitecturesData.model_validate(payload).model_dump()
    return success_response(data, data_source=settings.data_source)
