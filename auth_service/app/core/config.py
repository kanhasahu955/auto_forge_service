"""Auth service configuration — Redis, S3, WebSocket, monitoring."""
from functools import lru_cache
from pathlib import Path

from pydantic import AliasChoices, Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Backend .env path (auth_service/app/core/config.py -> backend/.env)
_BACKEND_ENV = Path(__file__).resolve().parent.parent.parent.parent / ".env"
_ENV_FILES = [str(_BACKEND_ENV), ".env"] if _BACKEND_ENV.exists() else [".env"]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="AUTH_",
        env_file=_ENV_FILES,
        extra="ignore",
    )

    app_name: str = "auth-service"
    service_name: str = "auth"
    port: int = 8001
    host: str = "0.0.0.0"
    api_prefix: str = "/api/v1/auth"
    environment: str = "development"
    log_level: str = "INFO"
    log_json: bool = False

    # Server — auto reload, workers (reload + workers incompatible)
    reload: bool = False
    workers: int = 1
    loop: str = "auto"  # auto | asyncio | uvloop
    # Set AUTH_RELOAD=true for dev; workers>1 for production

    # CORS — AUTH_CORS_ORIGINS or CORS_ORIGINS (JSON array of origins)
    # Use explicit origins when allow_credentials=True (browsers reject "*" with credentials)
    cors_origins: list[str] = Field(
        default=[
            "http://localhost:3000",
            "http://localhost:3001",
            "http://localhost:3002",
            "http://localhost:3003",
            "http://127.0.0.1:3000",
            "http://127.0.0.1:3001",
            "http://127.0.0.1:3002",
            "http://127.0.0.1:3003",
        ],
        validation_alias=AliasChoices("AUTH_CORS_ORIGINS", "CORS_ORIGINS"),
    )
    cors_allow_credentials: bool = True
    cors_allow_methods: list[str] = ["*"]
    cors_allow_headers: list[str] = ["*"]
    cors_expose_headers: list[str] = ["X-Trace-ID", "X-Request-ID"]
    cors_max_age: int = 600  # seconds

    # Rate limit
    rate_limit_enabled: bool = True
    rate_limit_default: str = "100/minute"  # per IP
    rate_limit_auth: str = "20/minute"  # login/register (register + auto-login = 2 requests)

    # Database — MySQL (aiomysql driver)
    database_url: str = "mysql+aiomysql://root:password@localhost:3306/auto_forge"
    database_pool_size: int = 5
    database_max_overflow: int = 10
    database_echo: bool = False  # SQL echo for debugging
    database_charset: str = "utf8mb4"  # MySQL utf8mb4 for full Unicode

    # JWT — fallback to JWT_SECRET from backend .env
    jwt_secret: str = Field(default="change-me-in-production", validation_alias=AliasChoices("AUTH_JWT_SECRET", "JWT_SECRET"))
    jwt_expire_minutes: int = 60
    jwt_refresh_expire_days: int = 7

    # Redis — fallback to REDIS_URL from backend .env
    redis_url: str = Field(default="redis://localhost:6379/0", validation_alias=AliasChoices("AUTH_REDIS_URL", "REDIS_URL"))
    redis_cache_ttl: int = 300  # seconds
    redis_queue_name: str = "auth:queue"

    # S3 / DigitalOcean Spaces
    s3_enabled: bool = False
    s3_endpoint: str = "https://nyc3.digitaloceanspaces.com"
    s3_bucket: str = ""
    s3_access_key: str = ""
    s3_secret_key: str = ""
    s3_region: str = "nyc3"

    # WebSocket / SSE (for realtime)
    websocket_enabled: bool = True
    websocket_path: str = "/ws"
    sse_path: str = "/sse"

    # Monitoring — Prometheus, Loki
    metrics_enabled: bool = True
    metrics_path: str = "/metrics"
    loki_enabled: bool = False
    loki_url: str = "http://localhost:3100"

    # Mail — fallback to SMTP_* / MAIL_FROM_* from backend .env
    mail_enabled: bool = False
    mail_host: str = Field(default="smtp.gmail.com", validation_alias=AliasChoices("AUTH_MAIL_HOST", "SMTP_HOST"))
    mail_port: int = Field(default=587, validation_alias=AliasChoices("AUTH_MAIL_PORT", "SMTP_PORT"))
    mail_username: str = Field(default="", validation_alias=AliasChoices("AUTH_MAIL_USERNAME", "SMTP_USER"))
    mail_password: str = Field(default="", validation_alias=AliasChoices("AUTH_MAIL_PASSWORD", "SMTP_PASS"))
    mail_from: str = Field(default="noreply@example.com", validation_alias=AliasChoices("AUTH_MAIL_FROM", "MAIL_FROM_EMAIL"))
    mail_from_name: str = Field(default="Auth Service", validation_alias=AliasChoices("AUTH_MAIL_FROM_NAME", "MAIL_FROM_NAME"))

    @property
    def mail_use_ssl(self) -> bool:
        """Port 465 uses implicit SSL."""
        return self.mail_port == 465

    @model_validator(mode="after")
    def _auto_enable_mail(self) -> "Settings":
        """Enable mail when SMTP credentials are present."""
        if self.mail_host and self.mail_username and self.mail_password:
            object.__setattr__(self, "mail_enabled", True)
        return self

    # Cookie — for token in response
    cookie_access_token_name: str = "access_token"
    cookie_max_age: int = 60 * 60  # seconds; set via jwt_expire_minutes * 60
    cookie_http_only: bool = True
    cookie_secure: bool = False  # True in production
    cookie_same_site: str = "lax"
    cookie_domain: str | None = None

    # Request security
    api_key_header: str = "X-API-Key"
    api_key: str = ""

    # Execution sandbox (Docker) — used by judge/code execution services
    sandbox_docker_image: str = "python:3.12-slim"
    sandbox_timeout_seconds: int = 30


@lru_cache
def get_config() -> Settings:
    return Settings()
