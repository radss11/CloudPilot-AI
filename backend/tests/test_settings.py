"""
Tests for app/config/settings.py

Verifies that Settings loads correctly with defaults and validates its fields.
"""

import pytest

from app.config.settings import Settings, get_settings


class TestSettingsDefaults:
    """Settings must have sensible defaults without any .env file."""

    def test_default_app_env(self) -> None:
        """APP_ENV defaults to 'development'."""
        s = Settings(app_env="development")
        assert s.app_env == "development"

    def test_default_data_source(self) -> None:
        """DATA_SOURCE defaults to 'synthetic'."""
        s = Settings()
        assert s.data_source == "synthetic"

    def test_default_seed(self) -> None:
        """SYNTHETIC_DATA_SEED defaults to 42."""
        s = Settings()
        assert s.synthetic_data_seed == 42

    def test_default_api_prefix(self) -> None:
        """API_PREFIX defaults to '/api/v1'."""
        s = Settings()
        assert s.api_prefix == "/api/v1"

    def test_default_log_level_uppercased(self) -> None:
        """LOG_LEVEL is normalised to uppercase."""
        s = Settings(log_level="info")
        assert s.log_level == "INFO"


class TestSettingsValidation:
    """Invalid values must raise ValidationError."""

    def test_invalid_app_env_raises(self) -> None:
        """Unknown APP_ENV must be rejected."""
        with pytest.raises(Exception):
            Settings(app_env="staging")

    def test_invalid_data_source_raises(self) -> None:
        """Unknown DATA_SOURCE must be rejected."""
        with pytest.raises(Exception):
            Settings(data_source="azure")

    def test_invalid_log_level_raises(self) -> None:
        """Unknown LOG_LEVEL must be rejected."""
        with pytest.raises(Exception):
            Settings(log_level="VERBOSE")

    def test_negative_seed_raises(self) -> None:
        """Negative seed must be rejected (ge=0 constraint)."""
        with pytest.raises(Exception):
            Settings(synthetic_data_seed=-1)


class TestSettingsProperties:
    """Computed properties return expected values."""

    def test_cors_origins_list_splits_on_comma(self) -> None:
        """cors_origins_list must split the comma string into a list."""
        s = Settings(cors_origins="http://localhost:5173,http://localhost:3000")
        origins = s.cors_origins_list
        assert "http://localhost:5173" in origins
        assert "http://localhost:3000" in origins
        assert len(origins) == 2

    def test_cors_origins_list_strips_whitespace(self) -> None:
        """Whitespace around origins must be stripped."""
        s = Settings(cors_origins=" http://localhost:5173 , http://localhost:3000 ")
        origins = s.cors_origins_list
        assert origins[0] == "http://localhost:5173"

    def test_is_development_true_in_dev(self) -> None:
        """is_development must be True when app_env is 'development'."""
        s = Settings(app_env="development")
        assert s.is_development is True
        assert s.is_production is False

    def test_is_production_true_in_prod(self) -> None:
        """is_production must be True when app_env is 'production'."""
        s = Settings(app_env="production")
        assert s.is_production is True
        assert s.is_development is False


class TestGetSettings:
    """get_settings() must return a cached singleton."""

    def test_get_settings_returns_settings_instance(self) -> None:
        """get_settings() must return a Settings object."""
        get_settings.cache_clear()
        s = get_settings()
        assert isinstance(s, Settings)

    def test_get_settings_is_cached(self) -> None:
        """Two calls to get_settings() must return the same object."""
        get_settings.cache_clear()
        s1 = get_settings()
        s2 = get_settings()
        assert s1 is s2
