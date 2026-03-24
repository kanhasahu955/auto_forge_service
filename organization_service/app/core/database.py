"""Async database engine, session — MySQL via aiomysql."""

from collections.abc import AsyncGenerator

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine, AsyncEngine

from app.core.config import get_config
from app.models.base import Base
from app.models import (  # noqa: F401 - register with metadata
    Activity,
    AttemptResult,
    Assessment,
    CandidateInvitation,
    MemberInvitation,
    Organization,
    OrganizationMember,
    Question,
    QuestionSubmission,
    TestAttempt,
)

_session_factory: async_sessionmaker[AsyncSession] | None = None


def _mysql_connect_args(charset: str = "utf8mb4") -> dict:
    return {"charset": charset}


def get_engine(
    database_url: str | None = None,
    *,
    pool_size: int | None = None,
    max_overflow: int | None = None,
    echo: bool | None = None,
    charset: str | None = None,
) -> AsyncEngine:
    cfg = get_config()
    url = database_url or cfg.database_url
    return create_async_engine(
        url,
        echo=echo if echo is not None else cfg.database_echo,
        pool_pre_ping=True,
        pool_size=pool_size or cfg.database_pool_size,
        max_overflow=max_overflow or cfg.database_max_overflow,
        pool_recycle=3600,
        connect_args=_mysql_connect_args(charset or cfg.database_charset),
    )


async def init_db(engine: AsyncEngine) -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


def set_session_factory(engine: AsyncEngine) -> None:
    global _session_factory
    _session_factory = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )


def get_session_factory() -> async_sessionmaker[AsyncSession]:
    """Return the async session factory (set during lifespan)."""
    if _session_factory is None:
        raise RuntimeError("Database not initialized — ensure app lifespan has run")
    return _session_factory


async def check_db_connected() -> tuple[bool, str]:
    if _session_factory is None:
        return False, "not_initialized"
    try:
        async with _session_factory() as session:
            await session.execute(text("SELECT 1"))
        return True, "connected"
    except Exception as e:
        return False, str(e) or "error"


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    if _session_factory is None:
        raise RuntimeError("Database not initialized")
    async with _session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
