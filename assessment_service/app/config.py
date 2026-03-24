"""Assessment service configuration."""
from functools import lru_cache
from pathlib import Path

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

_BACKEND_ENV = Path(__file__).resolve().parent.parent.parent / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="ASSESSMENT_",
        env_file=[str(_BACKEND_ENV), ".env"] if _BACKEND_ENV.exists() else [".env"],
        extra="ignore",
    )

    app_name: str = "assessment-service"
    service_name: str = "assessment"
    port: int = 8003
    api_prefix: str = "/api/v1/assessments"
    # MySQL local (auto_FORGE). For PG cloud: postgresql+asyncpg://user:pass@host:5432/auto_forge
    database_url: str = "mysql+aiomysql://root:password@localhost:3306/auto_FORGE"
    cors_origins: list[str] = Field(
        default=["*"],
        validation_alias=AliasChoices("ASSESSMENT_CORS_ORIGINS", "CORS_ORIGINS"),
    )
    redis_url: str = "redis://localhost:6379/2"


@lru_cache
def get_config() -> Settings:
    return Settings()
