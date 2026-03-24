#!/usr/bin/env python3
"""Check if MySQL and Redis are reachable before starting. Run: uv run python scripts/check_dev.py"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.core.config import get_config


async def check_mysql() -> bool:
    """Test MySQL connection."""
    cfg = get_config()
    url = cfg.database_url
    try:
        # Extract connection params
        if "mysql" not in url:
            print("❌ database_url does not look like MySQL")
            return False
        from sqlalchemy import text
        from sqlalchemy.ext.asyncio import create_async_engine

        engine = create_async_engine(url, pool_pre_ping=True)
        async with engine.begin() as conn:
            await conn.execute(text("SELECT 1"))
        await engine.dispose()
        print("✅ MySQL: connected")
        return True
    except Exception as e:
        print(f"❌ MySQL: {e}")
        return False


async def check_redis() -> bool:
    """Test Redis connection."""
    cfg = get_config()
    url = cfg.redis_url
    if not url or not url.startswith("redis"):
        print("⚠️  Redis URL not configured — rate limit will use memory")
        return True
    try:
        import redis.asyncio as redis
        client = redis.from_url(url, decode_responses=True)
        await client.ping()
        await client.close()
        print("✅ Redis: connected")
        return True
    except ImportError:
        print("⚠️  redis package not installed")
        return True
    except Exception as e:
        print(f"❌ Redis: {e}")
        print("   (Rate limit will fallback to memory, but refresh tokens won't work)")
        return False


async def main():
    print("Checking prerequisites for auth service...\n")
    mysql_ok = await check_mysql()
    redis_ok = await check_redis()
    print()
    if mysql_ok:
        print("Ready to start. Run: uv run python run.py")
        print("Docs: http://localhost:8001/api/v1/auth/docs")
        return 0
    print("Fix MySQL connection (check AUTH_DATABASE_URL in .env) and try again.")
    return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
