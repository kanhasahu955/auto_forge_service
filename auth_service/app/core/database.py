"""Async database engine, session — MySQL via aiomysql."""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine, AsyncEngine

from app.core.config import get_config
from app.models.base import Base

_session_factory: async_sessionmaker[AsyncSession] | None = None


def _mysql_connect_args(charset: str = "utf8mb4") -> dict:
    """MySQL connection args — charset, timezone."""
    return {"charset": charset}


class DatabaseManager:
    """Database connection manager — OOP wrapper for engine and sessions."""

    def __init__(self, database_url: str, pool_size: int = 5, max_overflow: int = 10, echo: bool = False):
        self._engine: AsyncEngine = create_async_engine(
            database_url,
            echo=echo,
            pool_pre_ping=True,
            pool_size=pool_size,
            max_overflow=max_overflow,
        )
        self._session_factory: async_sessionmaker[AsyncSession] | None = None

    @property
    def engine(self) -> AsyncEngine:
        return self._engine

    async def init_tables(self) -> None:
        """Create tables if not exist."""
        async with self._engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    def create_session_factory(self) -> async_sessionmaker[AsyncSession]:
        """Create and return session factory."""
        self._session_factory = async_sessionmaker(
            self._engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autocommit=False,
            autoflush=False,
        )
        return self._session_factory

    async def dispose(self) -> None:
        """Dispose engine and connections."""
        await self._engine.dispose()


# Legacy module-level API for backward compatibility
def get_engine(
    database_url: str | None = None,
    *,
    pool_size: int | None = None,
    max_overflow: int | None = None,
    echo: bool | None = None,
    charset: str | None = None,
) -> AsyncEngine:
    """Create async MySQL engine. Uses config if url not provided."""
    cfg = get_config()
    url = database_url or cfg.database_url
    return create_async_engine(
        url,
        echo=echo if echo is not None else cfg.database_echo,
        pool_pre_ping=True,
        pool_size=pool_size or cfg.database_pool_size,
        max_overflow=max_overflow or cfg.database_max_overflow,
        pool_recycle=3600,  # MySQL: reconnect idle connections after 1h
        connect_args=_mysql_connect_args(charset or cfg.database_charset),
    )


async def init_db(engine) -> None:
    """Create tables if not exist."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


def set_session_factory(engine) -> None:
    """Set global session factory (call from lifespan)."""
    global _session_factory
    _session_factory = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )


def get_session_factory() -> async_sessionmaker[AsyncSession]:
    """Get session factory for GraphQL/middleware. Raises if not initialized."""
    if _session_factory is None:
        raise RuntimeError("Database not initialized")
    return _session_factory


async def check_db_connected() -> tuple[bool, str]:
    """Ping MySQL. Returns (connected, message)."""
    if _session_factory is None:
        return False, "not_initialized"
    try:
        from sqlalchemy import text
        async with _session_factory() as session:
            await session.execute(text("SELECT 1"))
        return True, "connected"
    except Exception as e:
        return False, str(e) or "error"


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """Dependency: yield a DB session. Commits on success, rolls back on error."""
    if _session_factory is None:
        raise RuntimeError("Database not initialized")
    async with _session_factory() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        else:
            await session.commit()
