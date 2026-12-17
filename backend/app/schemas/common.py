"""
Shared Pydantic schemas used across all API responses.

Every endpoint wraps its payload in the standard ApiResponse envelope so that
consumers always deal with a consistent structure regardless of the route.

Success envelope:
    {
        "success": true,
        "data": { ... },
        "metadata": {
            "data_source": "synthetic",
            "request_id": "uuid",
            "timestamp": "2024-01-15T10:30:00Z",
            "duration_ms": 42
        }
    }

Error envelope:
    {
        "success": false,
        "error": {
            "code": "RESOURCE_NOT_FOUND",
            "message": "...",
            "detail": null
        },
        "metadata": { ... }
    }
"""

from datetime import datetime, timezone
from typing import Any, Generic, TypeVar
from uuid import uuid4

from pydantic import BaseModel, Field

# Generic type variable for the data payload.
T = TypeVar("T")


class ResponseMetadata(BaseModel):
    """Metadata attached to every API response."""

    data_source: str = Field(
        default="synthetic",
        description="Origin of the data. 'synthetic' or 'aws_live'.",
        examples=["synthetic"],
    )
    request_id: str = Field(
        default_factory=lambda: str(uuid4()),
        description="Unique identifier for this request, useful for log correlation.",
    )
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="UTC timestamp when the response was generated.",
    )
    duration_ms: int | None = Field(
        default=None,
        description="Server-side processing time in milliseconds.",
        ge=0,
    )


class ApiError(BaseModel):
    """Structured error payload included when success is False."""

    code: str = Field(
        description="Machine-readable error code.",
        examples=["RESOURCE_NOT_FOUND"],
    )
    message: str = Field(
        description="Human-readable error description.",
        examples=["No resources found for account_id: acc_001"],
    )
    detail: Any = Field(
        default=None,
        description="Optional extra context (e.g. field-level validation errors).",
    )


class ApiResponse(BaseModel, Generic[T]):
    """Standard API response envelope for successful responses.

    Usage:
        return ApiResponse[DashboardSummary](data=summary)
    """

    success: bool = Field(default=True)
    data: T
    metadata: ResponseMetadata = Field(default_factory=ResponseMetadata)


class ApiErrorResponse(BaseModel):
    """Standard API response envelope for error responses."""

    success: bool = Field(default=False)
    error: ApiError
    metadata: ResponseMetadata = Field(default_factory=ResponseMetadata)


# ── Convenience constructors ───────────────────────────────────────────────────

def success_response(data: Any, data_source: str = "synthetic") -> dict[str, Any]:
    """Build a standard success response dict.

    Preferred over constructing ApiResponse directly in route handlers because
    it enforces the data_source field.

    Args:
        data: The payload to include under the "data" key.
        data_source: Origin of the data. Defaults to "synthetic".

    Returns:
        A dict matching the ApiResponse schema.
    """
    return {
        "success": True,
        "data": data,
        "metadata": {
            "data_source": data_source,
            "request_id": str(uuid4()),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    }


def error_response(
    code: str,
    message: str,
    detail: Any = None,
) -> dict[str, Any]:
    """Build a standard error response dict.

    Args:
        code: Machine-readable error code (e.g. "RESOURCE_NOT_FOUND").
        message: Human-readable description.
        detail: Optional additional context.

    Returns:
        A dict matching the ApiErrorResponse schema.
    """
    return {
        "success": False,
        "error": {
            "code": code,
            "message": message,
            "detail": detail,
        },
        "metadata": {
            "data_source": "synthetic",
            "request_id": str(uuid4()),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    }
