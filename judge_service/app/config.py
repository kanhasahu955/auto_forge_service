"""Judge service configuration."""
from functools import lru_cache
from pathlib import Path

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

_BACKEND_ENV = Path(__file__).resolve().parent.parent.parent / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="JUDGE_",
        env_file=[str(_BACKEND_ENV), ".env"] if _BACKEND_ENV.exists() else [".env"],
        extra="ignore",
    )

    app_name: str = "judge-service"
    service_name: str = "judge"
    port: int = 8005
    api_prefix: str = "/api/v1/judge"
    cors_origins: list[str] = Field(
        default=["*"],
        validation_alias=AliasChoices("JUDGE_CORS_ORIGINS", "CORS_ORIGINS"),
    )
    redis_url: str = "redis://localhost:6379/4"
    queue_name: str = "execution"
    sandbox_url: str = "http://code-runner:9000"  # worker


@lru_cache
def get_config() -> Settings:
    return Settings()
