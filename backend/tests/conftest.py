"""
Shared pytest fixtures for CloudPilot AI backend tests.

The TestClient fixture creates a fresh app instance for each test session.
Environment is forced to "test" so production guards do not interfere.
"""

import pytest
from fastapi.testclient import TestClient

from app.config.settings import Settings, get_settings
from app.main import create_app


@pytest.fixture(scope="session")
def test_settings() -> Settings:
    """Return a Settings instance configured for testing.

    Clears the lru_cache so a fresh settings object is created with test values,
    then restores the original after the session.
    """
    get_settings.cache_clear()
    # Override specific settings for the test environment.
    import os
    os.environ.setdefault("APP_ENV", "test")
    os.environ.setdefault("DATA_SOURCE", "synthetic")
    os.environ.setdefault("LOG_LEVEL", "WARNING")  # quieter test output

    settings = Settings(app_env="test", data_source="synthetic", log_level="WARNING")
    return settings


@pytest.fixture(scope="session")
def client(test_settings: Settings) -> TestClient:
    """Return a TestClient for the FastAPI application.

    Uses session scope so the app is created once and reused across all tests,
    matching the behaviour of a running server.
    """
    # Inject test settings into the dependency before creating the app.
    get_settings.cache_clear()
    app = create_app()
    # Override the settings dependency so routes use test_settings.
    app.dependency_overrides[get_settings] = lambda: test_settings
    return TestClient(app)
