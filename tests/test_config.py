"""
Tests for configuration management.
"""

import pytest

from app.config import Settings, get_settings


class TestSettings:
    """Test cases for settings configuration."""

    def test_settings_creation(self):
        """Test that settings can be created."""
        settings = Settings()
        assert settings is not None
        assert hasattr(settings, 'ENVIRONMENT')
        assert hasattr(settings, 'DEBUG')

    def test_default_values(self):
        """Test default configuration values."""
        settings = Settings()

        assert settings.ENVIRONMENT == "development"
        assert settings.DEBUG is True
        assert settings.HOST == "0.0.0.0"
        assert settings.PORT == 8000
        assert settings.LOG_LEVEL == "INFO"
        assert settings.API_V1_PREFIX == "/api/v1"
        assert settings.SAMPLE_RATE == 16000

    def test_cors_origins_parsing(self):
        """Test CORS origins parsing from environment variable."""
        settings = Settings(CORS_ORIGINS="http://localhost:3000,http://localhost:8000")
        assert settings.CORS_ORIGINS == ["http://localhost:3000", "http://localhost:8000"]

    def test_get_settings_function(self):
        """Test get_settings function returns valid settings."""
        settings = get_settings()
        assert isinstance(settings, Settings)
        assert hasattr(settings, 'ENVIRONMENT')
