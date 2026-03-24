"""Rate limiting middleware — uses slowapi."""

from fastapi import FastAPI, Request
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address

from app.core.config import get_config
from app.core.logging_config import get_logger

logger = get_logger("auth_service.rate_limit")


def get_identifier(request: Request) -> str:
    """Rate limit key: IP or X-Forwarded-For if behind proxy."""
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return get_remote_address(request)


def setup_rate_limit(app: FastAPI) -> Limiter | None:
    """Configure rate limiting. Returns Limiter if enabled."""
    cfg = get_config()
    if not cfg.rate_limit_enabled:
        return None

    # Use memory:// to avoid 500 when Redis is down (docs/health must work without Redis)
    storage = "memory://"

    limiter = Limiter(
        key_func=get_identifier,
        default_limits=[cfg.rate_limit_default],
        storage_uri=storage,
    )
    app.state.limiter = limiter

    def rate_limit_exceeded_handler(request: Request, exc: RateLimitExceeded):
        client = get_identifier(request)
        logger.warning("rate_limit_exceeded", component="security", client=client, path=request.url.path, detail=exc.detail)
        return _rate_limit_exceeded_handler(request, exc)

    app.add_exception_handler(RateLimitExceeded, rate_limit_exceeded_handler)
    app.add_middleware(SlowAPIMiddleware)
    return limiter
