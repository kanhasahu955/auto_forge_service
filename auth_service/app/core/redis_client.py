"""Redis client — cache, queue, refresh token storage."""

from typing import Any

from app.core.config import get_config

_redis_client: Any = None


async def get_redis():
    """Get async Redis client. Lazy init on first use."""
    global _redis_client
    if _redis_client is None:
        try:
            import redis.asyncio as redis
            cfg = get_config()
            _redis_client = redis.from_url(cfg.redis_url, decode_responses=True)
        except ImportError:
            return None
    return _redis_client


async def redis_set(key: str, value: str, ttl_seconds: int | None = None) -> bool:
    """Set key in Redis. Returns False if Redis unavailable."""
    client = await get_redis()
    if not client:
        return False
    try:
        if ttl_seconds:
            await client.setex(key, ttl_seconds, value)
        else:
            await client.set(key, value)
        return True
    except Exception:
        return False


async def redis_get(key: str) -> str | None:
    """Get key from Redis. Returns None if not found or Redis unavailable."""
    client = await get_redis()
    if not client:
        return None
    try:
        return await client.get(key)
    except Exception:
        return None


async def redis_delete(key: str) -> bool:
    """Delete key from Redis."""
    client = await get_redis()
    if not client:
        return False
    try:
        await client.delete(key)
        return True
    except Exception:
        return False


async def check_redis_connected() -> tuple[bool, str]:
    """Ping Redis. Returns (connected, message)."""
    client = await get_redis()
    if not client:
        return False, "redis_not_installed"
    try:
        await client.ping()
        return True, "connected"
    except Exception as e:
        return False, str(e) or "error"


async def redis_close() -> None:
    """Close Redis connection."""
    global _redis_client
    if _redis_client:
        try:
            await _redis_client.close()
        except Exception:
            pass
        _redis_client = None
