"""
Configuration management for Twilio-YAMNet application.

Provides environment-specific configuration with validation and type safety.
"""

import os
from typing import List, Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings with environment variable validation."""

    # Environment
    ENVIRONMENT: str = Field(default="development", env="ENVIRONMENT")
    DEBUG: bool = Field(default=True, env="DEBUG")

    # Server Configuration
    HOST: str = Field(default="0.0.0.0", env="HOST")
    PORT: int = Field(default=8000, env="PORT")

    # CORS Configuration
    CORS_ORIGINS: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8000"],
        env="CORS_ORIGINS"
    )

    # Logging
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")

    # Twilio Configuration
    TWILIO_ACCOUNT_SID: Optional[str] = Field(default=None, env="TWILIO_ACCOUNT_SID")
    TWILIO_AUTH_TOKEN: Optional[str] = Field(default=None, env="TWILIO_AUTH_TOKEN")
    TWILIO_NUMBER: Optional[str] = Field(default=None, env="TWILIO_NUMBER")

    # Ngrok Configuration (for webhook development)
    NGROK_URL: Optional[str] = Field(default=None, env="NGROK_URL")

    # Database Configuration (for future use)
    DATABASE_URL: Optional[str] = Field(default=None, env="DATABASE_URL")

    # API Configuration
    API_V1_PREFIX: str = "/api/v1"
    API_TITLE: str = "Twilio-YAMNet Audio Classification API"
    API_DESCRIPTION: str = "Real-time audio classification using YAMNet with Twilio integration"
    API_VERSION: str = "1.0.0"

    # Audio Processing Configuration
    SAMPLE_RATE: int = Field(default=16000, env="SAMPLE_RATE")
    MAX_AUDIO_DURATION: int = Field(default=30, env="MAX_AUDIO_DURATION")  # seconds

    model_config = {
        "env_file": ".env",
        "case_sensitive": False,
        "extra": "ignore"  # Allow extra environment variables
    }

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        """Parse CORS origins from environment variable."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v

    @field_validator("TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "TWILIO_NUMBER")
    @classmethod
    def validate_twilio_config(cls, v, info):
        """Validate Twilio configuration when in production."""
        if info.data.get("ENVIRONMENT") == "production" and not v:
            raise ValueError(f"{info.field_name} is required in production environment")
        return v

    @field_validator("NGROK_URL")
    @classmethod
    def validate_ngrok_url(cls, v):
        """Validate ngrok URL format."""
        if v and not v.startswith(("http://", "https://")):
            raise ValueError("NGROK_URL must be a valid HTTP/HTTPS URL")
        return v


# Create global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Get application settings instance."""
    return settings
