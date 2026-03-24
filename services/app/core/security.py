"""JWT token creation and verification."""
from datetime import datetime, timedelta, timezone
from typing import Any

from jose import JWTError, jwt
from pydantic import BaseModel


class TokenData(BaseModel):
    """Payload stored in JWT."""

    sub: str  # subject (e.g. user_id)
    exp: datetime
    iat: datetime
    scopes: list[str] = []


def _get_secret() -> str:
    from app.config import get_config

    return getattr(get_config(), "jwt_secret", "change-me-in-production")


def _get_algorithm() -> str:
    return "HS256"


def _get_expiry_minutes() -> int:
    from app.config import get_config

    return getattr(get_config(), "jwt_expire_minutes", 60)


def create_access_token(sub: str, scopes: list[str] | None = None) -> str:
    """Create a JWT access token."""
    now = datetime.now(timezone.utc)
    exp = now + timedelta(minutes=_get_expiry_minutes())
    payload: dict[str, Any] = {
        "sub": sub,
        "exp": exp,
        "iat": now,
        "scopes": scopes or [],
    }
    return jwt.encode(payload, _get_secret(), algorithm=_get_algorithm())


def verify_token(token: str) -> TokenData | None:
    """Verify JWT and return TokenData or None if invalid."""
    try:
        payload = jwt.decode(token, _get_secret(), algorithms=[_get_algorithm()])
        return TokenData(
            sub=payload["sub"],
            exp=datetime.fromtimestamp(payload["exp"], tz=timezone.utc),
            iat=datetime.fromtimestamp(payload["iat"], tz=timezone.utc),
            scopes=payload.get("scopes", []),
        )
    except (JWTError, KeyError):
        return None
