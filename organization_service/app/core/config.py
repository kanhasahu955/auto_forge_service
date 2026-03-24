"""Organization service configuration — DB, Redis, CORS, logging."""
from functools import lru_cache
from pathlib import Path

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# Backend .env path (organization_service/app/core/config.py -> backend/.env)
_BACKEND_ENV = Path(__file__).resolve().parent.parent.parent.parent / ".env"
_ENV_FILES = [str(_BACKEND_ENV), ".env"] if _BACKEND_ENV.exists() else [".env"]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="ORG_",
        env_file=_ENV_FILES,
        extra="ignore",
    )

    app_name: str = "organization-service"
    service_name: str = "organization"
    port: int = 8007
    host: str = "0.0.0.0"
    api_prefix: str = "/api/v1/organizations"
    environment: str = "development"
    log_level: str = "INFO"
    log_json: bool = False

    # CORS — ORG_CORS_ORIGINS or CORS_ORIGINS (JSON array)
    cors_origins: list[str] = Field(
        default=["*"],
        validation_alias=AliasChoices("ORG_CORS_ORIGINS", "CORS_ORIGINS"),
    )
    cors_allow_credentials: bool = True
    cors_allow_methods: list[str] = ["*"]
    cors_allow_headers: list[str] = ["*"]
    cors_expose_headers: list[str] = ["X-Trace-ID", "X-Request-ID"]
    cors_max_age: int = 600

    # Server
    reload: bool = False
    workers: int = 1

    # Database — fallback to API_DATABASE_URL or AUTH_DATABASE_URL from backend .env
    database_url: str = Field(
        default="mysql+aiomysql://root:password@localhost:3306/auto_forge",
        validation_alias=AliasChoices("ORG_DATABASE_URL", "API_DATABASE_URL", "AUTH_DATABASE_URL"),
    )
    database_pool_size: int = 5
    database_max_overflow: int = 10
    database_echo: bool = False
    database_charset: str = "utf8mb4"

    # Redis — fallback to REDIS_URL from backend .env
    redis_url: str = Field(
        default="redis://localhost:6379/0",
        validation_alias=AliasChoices("ORG_REDIS_URL", "REDIS_URL"),
    )


@lru_cache
def get_config() -> Settings:
    return Settings()
