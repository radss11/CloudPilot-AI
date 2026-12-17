"""
Application settings loaded from environment variables.

Uses pydantic-settings so every value is type-validated on startup.
Defaults are suitable for local development without any .env file.
"""

from functools import lru_cache
from typing import Annotated

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for CloudPilot AI backend.

    All values are read from environment variables (case-insensitive).
    A .env file in the backend directory is loaded automatically.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        # Extra environment variables are ignored — prevents unexpected config leakage.
        extra="ignore",
    )

    # ── Application ────────────────────────────────────────────────────────────
    app_env: Annotated[str, Field(default="development")] = "development"
    log_level: Annotated[str, Field(default="INFO")] = "INFO"

    # ── Data ───────────────────────────────────────────────────────────────────
    data_source: Annotated[str, Field(default="synthetic")] = "synthetic"
    synthetic_data_seed: Annotated[int, Field(default=42, ge=0)] = 42

    # ── API ────────────────────────────────────────────────────────────────────
    api_prefix: Annotated[str, Field(default="/api/v1")] = "/api/v1"
    # CORS origins stored as a comma-separated string in the env var,
    # validated and split into a list here.
    cors_origins: Annotated[str, Field(default="http://localhost:5173,http://localhost:3000")] = (
        "http://localhost:5173,http://localhost:3000"
    )

    @field_validator("app_env")
    @classmethod
    def validate_app_env(cls, v: str) -> str:
        """Ensure APP_ENV is one of the recognised values."""
        allowed = {"development", "production", "test"}
        if v not in allowed:
            raise ValueError(f"app_env must be one of {allowed}, got '{v}'")
        return v

    @field_validator("data_source")
    @classmethod
    def validate_data_source(cls, v: str) -> str:
        """Ensure DATA_SOURCE is a recognised value."""
        allowed = {"synthetic", "aws_live"}
        if v not in allowed:
            raise ValueError(f"data_source must be one of {allowed}, got '{v}'")
        return v

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Ensure LOG_LEVEL is a standard Python logging level."""
        allowed = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        upper = v.upper()
        if upper not in allowed:
            raise ValueError(f"log_level must be one of {allowed}, got '{v}'")
        return upper

    @property
    def cors_origins_list(self) -> list[str]:
        """Return CORS origins as a list, stripping whitespace from each entry."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_development(self) -> bool:
        """True when running in development mode."""
        return self.app_env == "development"

    @property
    def is_production(self) -> bool:
        """True when running in production mode."""
        return self.app_env == "production"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the cached Settings instance.

    Using lru_cache means the .env file is read once at startup, not on
    every request. The cache can be cleared in tests with get_settings.cache_clear().
    """
    return Settings()
