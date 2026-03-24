"""Cookie helper — set token in response cookie."""

from fastapi import Response

from app.core.config import get_config


def set_access_token_cookie(response: Response, token: str) -> None:
    """Set access_token in response cookie (HttpOnly, Secure in prod)."""
    cfg = get_config()
    response.set_cookie(
        key=cfg.cookie_access_token_name,
        value=token,
        max_age=cfg.cookie_max_age,
        httponly=cfg.cookie_http_only,
        secure=cfg.cookie_secure,
        samesite=cfg.cookie_same_site,
        path="/",
        domain=cfg.cookie_domain or None,
    )


def delete_access_token_cookie(response: Response) -> None:
    """Remove access_token cookie (for logout)."""
    cfg = get_config()
    response.delete_cookie(
        key=cfg.cookie_access_token_name,
        path="/",
        domain=cfg.cookie_domain or None,
    )
