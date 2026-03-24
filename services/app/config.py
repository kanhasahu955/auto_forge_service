"""Application configuration — email, database, logging, sessions, etc."""
from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="API_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ── App ────────────────────────────────────────────────────────────────────
    app_name: str = "auto-forge-api"
    api_prefix: str = "/api/v1"
    cors_origins: List[str] = ["*"]
    debug: bool = False
    environment: str = "development"

    # ── JWT / Auth ────────────────────────────────────────────────────────────
    jwt_secret: str = "change-me-in-production"
    jwt_expire_minutes: int = 60

    # ── Database ──────────────────────────────────────────────────────────────
    # MySQL local (auto_FORGE). For PG cloud: postgresql+asyncpg://user:pass@host:5432/auto_forge
    database_url: str = "mysql+aiomysql://root:password@localhost:3306/auto_FORGE"
    database_echo: bool = False  # SQL echo for debugging
    database_pool_size: int = 10
    database_max_overflow: int = 5

    # ── Email ──────────────────────────────────────────────────────────────────
    mail_enabled: bool = False
    mail_host: str = "smtp.gmail.com"
    mail_port: int = 587
    mail_username: str = ""
    mail_password: str = ""
    mail_from_email: str = "noreply@autoforge.local"
    mail_from_name: str = "Auto Forge"
    mail_use_tls: bool = True
    mail_use_ssl: bool = False
    # Email templates directory (relative to app root or absolute)
    mail_templates_dir: str = "templates/email"

    # ── Logging ────────────────────────────────────────────────────────────────
    log_level: str = "INFO"
    log_json: bool = False  # True for production (JSON), False for colored dev
    log_request_id: bool = True

    # ── Sessions ──────────────────────────────────────────────────────────────
    session_secret_key: str = "change-me-session-secret-min-32-chars"
    session_cookie_name: str = "session"
    session_max_age_seconds: int = 86400 * 7  # 7 days
    session_https_only: bool = False
    session_same_site: str = "lax"  # lax | strict | none

    # ── WebSocket ─────────────────────────────────────────────────────────────
    websocket_ping_interval: float = 20.0
    websocket_ping_timeout: float = 20.0

    @field_validator("database_url", mode="before")
    @classmethod
    def ensure_sqlite_dir(cls, v: str) -> str:
        if "sqlite" in str(v) and ":///./" in str(v):
            path = str(v).split("///./")[-1].split("?")[0]
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        return v

    @property
    def is_development(self) -> bool:
        return self.environment.lower() in ("development", "dev")


@lru_cache
def get_config() -> Settings:
    return Settings()
