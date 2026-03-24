"""Request security — Bearer + Cookie auth schemes, API key."""

from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import APIKeyHeader, HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import get_config

# Bearer token (Authorization: Bearer <token>)
http_bearer = HTTPBearer(auto_error=False)

# Cookie-based token (reads access_token from cookie)
# OAuth2PasswordBearer is for form data; we use custom dependency for cookie


def get_token_from_request(request: Request) -> str | None:
    """
    Extract token from request: Bearer header first, then cookie.
    Used by get_current_user when credentials are needed.
    """
    # 1. Bearer header
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.lower().startswith("bearer "):
        return auth_header[7:].strip()

    # 2. Cookie
    cfg = get_config()
    return request.cookies.get(cfg.cookie_access_token_name)


async def get_credentials_from_request(
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(http_bearer)],
) -> str | None:
    """
    Dependency: return token from Bearer or Cookie.
    Returns None if neither present.
    """
    if credentials and credentials.credentials:
        return credentials.credentials.strip()
    return get_token_from_request(request)


# Optional API key for service-to-service (if AUTH_API_KEY is set)
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def verify_api_key(api_key: Annotated[str | None, Depends(api_key_header)]) -> bool:
    """Optional: verify API key for internal service calls."""
    cfg = get_config()
    if not cfg.api_key:
        return True  # Disabled
    return api_key == cfg.api_key if api_key else False
