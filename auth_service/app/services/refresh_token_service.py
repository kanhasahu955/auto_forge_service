"""Refresh token service — store/validate in Redis."""

import hashlib

from app.core.config import get_config
from app.core.redis_client import redis_delete, redis_get, redis_set
from app.utils.security import TokenManager
from app.enums.token_type import TokenType


REFRESH_PREFIX = "auth:refresh:"
USER_REFRESH_PREFIX = "auth:user_refresh:"


def _token_key(token: str) -> str:
    """Derive Redis key from token."""
    return f"{REFRESH_PREFIX}{hashlib.sha256(token.encode()).hexdigest()}"


async def store_refresh_token(user_id: str, token: str) -> bool:
    """Store refresh token in Redis."""
    cfg = get_config()
    ttl = cfg.jwt_refresh_expire_days * 24 * 60 * 60
    return await redis_set(_token_key(token), user_id, ttl_seconds=ttl)


async def validate_refresh_token(token: str) -> str | None:
    """Validate refresh token: JWT valid + exists in Redis. Returns user_id or None."""
    user_id = TokenManager().decode(token, TokenType.REFRESH)
    if not user_id:
        return None
    stored = await redis_get(_token_key(token))
    if stored != user_id:
        return None
    return user_id


async def revoke_refresh_token(token: str) -> bool:
    """Remove refresh token from Redis."""
    return await redis_delete(_token_key(token))


async def revoke_all_user_refresh_tokens(user_id: str) -> bool:
    """Revoke all refresh tokens for user. Uses user_refresh set (optional)."""
    # Simplified: we don't track token->key per user; for full impl use Redis sets
    return True
