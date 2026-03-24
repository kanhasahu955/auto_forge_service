"""Async database manager — SQLAlchemy 2.0."""
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import get_config
from app.core.logging import get_logger

log = get_logger("database")

_engine = None
_session_factory = None


class Base(DeclarativeBase):
    """SQLAlchemy declarative base."""

    pass


def init_db() -> None:
    """Initialize database engine and session factory."""
    global _engine, _session_factory
    cfg = get_config()
    _engine = create_async_engine(
        cfg.database_url,
        echo=cfg.database_echo,
        pool_size=cfg.database_pool_size,
        max_overflow=cfg.database_max_overflow,
    )
    _session_factory = async_sessionmaker(
        _engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )
    log.info("db_initialized", url=cfg.database_url.split("/")[-1])


async def close_db() -> None:
    """Close database connections."""
    global _engine
    if _engine:
        await _engine.dispose()
        log.info("db_closed")


def get_session_factory() -> async_sessionmaker[AsyncSession]:
    """Get session factory. Call init_db() first."""
    if _session_factory is None:
        init_db()
    return _session_factory


@asynccontextmanager
async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """Async context manager for database sessions."""
    factory = get_session_factory()
    async with factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
