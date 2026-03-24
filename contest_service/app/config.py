"""Contest service configuration."""
from functools import lru_cache
from pathlib import Path

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

_BACKEND_ENV = Path(__file__).resolve().parent.parent.parent / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="CONTEST_",
        env_file=[str(_BACKEND_ENV), ".env"] if _BACKEND_ENV.exists() else [".env"],
        extra="ignore",
    )

    app_name: str = "contest-service"
    service_name: str = "contest"
    port: int = 8009
    api_prefix: str = "/api/v1/contests"
    database_url: str = "mysql+aiomysql://root:password@localhost:3306/auto_FORGE"
    redis_url: str = "redis://localhost:6379/7"  # leaderboard shards
    cors_origins: list[str] = Field(
        default=["*"],
        validation_alias=AliasChoices("CONTEST_CORS_ORIGINS", "CORS_ORIGINS"),
    )


@lru_cache
def get_config() -> Settings:
    return Settings()
