"""Redis client — cache, queue."""

from typing import Any

from app.core.config import get_config

_redis_client: Any = None


async def get_redis():
    global _redis_client
    if _redis_client is None:
        try:
            import redis.asyncio as redis
            cfg = get_config()
            _redis_client = redis.from_url(cfg.redis_url, decode_responses=True)
        except ImportError:
            return None
    return _redis_client


async def check_redis_connected() -> tuple[bool, str]:
    client = await get_redis()
    if not client:
        return False, "redis_not_installed"
    try:
        await client.ping()
        return True, "connected"
    except Exception as e:
        return False, str(e) or "error"


async def redis_close() -> None:
    global _redis_client
    if _redis_client:
        try:
            await _redis_client.close()
        except Exception:
            pass
        _redis_client = None
