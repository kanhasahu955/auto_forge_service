"""Server-side session middleware — signed cookies."""
from typing import Any

from starlette.middleware.sessions import SessionMiddleware
from starlette.requests import Request

from app.config import get_config
from app.core.logging import get_logger

log = get_logger("session")


def get_session_config() -> dict[str, Any]:
    """Session middleware config from settings."""
    cfg = get_config()
    return {
        "secret_key": cfg.session_secret_key,
        "session_cookie": cfg.session_cookie_name,
        "max_age": cfg.session_max_age_seconds,
        "same_site": cfg.session_same_site,
        "https_only": cfg.session_https_only,
    }


def get_session(request: Request) -> dict[str, Any]:
    """Get session dict from request."""
    return request.session


__all__ = ["SessionMiddleware", "get_session_config", "get_session"]
