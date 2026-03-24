"""Shared JWT utilities — for services that need to validate tokens from auth-service."""
import os
from typing import Any

from jose import JWTError, jwt

# Use same secret as auth-service. Set AUTH_JWT_SECRET or JWT_SECRET in env.
DEFAULT_SECRET = os.getenv("AUTH_JWT_SECRET") or os.getenv("JWT_SECRET") or "change-me-in-production"


def decode_token(token: str, secret: str = DEFAULT_SECRET) -> dict[str, Any] | None:
    """Decode and validate JWT. Returns payload or None if invalid."""
    try:
        return jwt.decode(token, secret, algorithms=["HS256"])
    except JWTError:
        return None


def get_user_id_from_token(token: str, secret: str = DEFAULT_SECRET) -> str | None:
    """Extract user id (sub) from JWT. Returns None if invalid."""
    payload = decode_token(token, secret)
    if not payload or payload.get("type") != "access":
        return None
    sub = payload.get("sub")
    return str(sub) if sub else None
