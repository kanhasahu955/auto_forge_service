"""Base config for all services."""
from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class BaseServiceSettings(BaseSettings):
    """Extend per-service with service-specific vars."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    environment: str = "development"
    debug: bool = False
    log_level: str = "INFO"
    log_json: bool = False
    cors_origins: List[str] = ["*"]

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # JWT (for auth-service and gateway)
    jwt_secret: str = "change-me-in-production"
    jwt_expire_minutes: int = 60

    @property
    def is_development(self) -> bool:
        return self.environment.lower() in ("development", "dev")
