"""Billing service configuration."""
from functools import lru_cache
from pathlib import Path

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

_BACKEND_ENV = Path(__file__).resolve().parent.parent.parent / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="BILLING_",
        env_file=[str(_BACKEND_ENV), ".env"] if _BACKEND_ENV.exists() else [".env"],
        extra="ignore",
    )

    app_name: str = "billing-service"
    service_name: str = "billing"
    port: int = 8012
    api_prefix: str = "/api/v1/billing"
    database_url: str = "mysql+aiomysql://root:password@localhost:3306/auto_FORGE"
    cors_origins: list[str] = Field(
        default=["*"],
        validation_alias=AliasChoices("BILLING_CORS_ORIGINS", "CORS_ORIGINS"),
    )


@lru_cache
def get_config() -> Settings:
    return Settings()
