"""Security utilities — OOP: PasswordHasher, TokenManager."""

from datetime import datetime, timedelta, timezone
from typing import Protocol

import bcrypt
from jose import JWTError, jwt

from app.constants.validation import DEFAULT_TOKEN_EXPIRE_MINUTES
from app.core.config import get_config
from app.enums.token_type import TokenType


class PasswordHasher:
    """Password hashing and verification — bcrypt."""

    @staticmethod
    def hash(plain: str) -> str:
        """Hash password with bcrypt."""
        return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    @staticmethod
    def verify(plain: str, hashed: str) -> bool:
        """Verify plain password against hash."""
        try:
            return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
        except (ValueError, TypeError):
            return False


class TokenManager:
    """JWT token creation and decoding."""

    def __init__(
        self,
        secret: str | None = None,
        expire_minutes: int | None = None,
        refresh_expire_days: int | None = None,
    ):
        cfg = get_config()
        self._secret = secret or cfg.jwt_secret
        self._expire_minutes = expire_minutes or cfg.jwt_expire_minutes
        self._refresh_expire_days = refresh_expire_days or getattr(cfg, "jwt_refresh_expire_days", 7)

    def create(
        self,
        subject: str,
        token_type: TokenType = TokenType.ACCESS,
        expires_delta: timedelta | None = None,
    ) -> str:
        """Create JWT. subject is typically user id."""
        now = datetime.now(timezone.utc)
        if token_type == TokenType.REFRESH:
            delta = timedelta(days=self._refresh_expire_days)
        else:
            delta = expires_delta or timedelta(minutes=self._expire_minutes)
        expire = now + delta
        payload = {
            "sub": subject,
            "exp": expire,
            "iat": now,
            "type": token_type.value,
        }
        return jwt.encode(payload, self._secret, algorithm="HS256")

    def decode(self, token: str, expected_type: TokenType = TokenType.ACCESS) -> str | None:
        """Decode JWT and return subject (user id) or None if invalid."""
        try:
            payload = jwt.decode(token, self._secret, algorithms=["HS256"])
            if payload.get("type") != expected_type.value:
                return None
            sub = payload.get("sub")
            return str(sub) if sub else None
        except JWTError:
            return None

    @property
    def expires_in_seconds(self) -> int:
        """Access token expiry in seconds for response."""
        return self._expire_minutes * 60

    @property
    def refresh_expires_in_seconds(self) -> int:
        """Refresh token expiry in seconds for response."""
        return self._refresh_expire_days * 24 * 60 * 60


# Convenience module-level functions for backward compatibility
def hash_password(plain: str) -> str:
    return PasswordHasher.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    return PasswordHasher.verify(plain, hashed)


def create_access_token(subject: str, expires_delta: timedelta | None = None) -> str:
    return TokenManager().create(subject, TokenType.ACCESS, expires_delta)


def decode_access_token(token: str) -> str | None:
    return TokenManager().decode(token, TokenType.ACCESS)
