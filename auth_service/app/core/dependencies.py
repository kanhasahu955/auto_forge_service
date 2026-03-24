"""FastAPI dependencies — auth, session."""
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.core.security import get_credentials_from_request
from app.enums.token_type import TokenType
from app.exceptions.auth import (
    InvalidTokenError,
    NotAuthenticatedError,
    UserDeactivatedError,
    UserNotFoundError,
)
from app.models.user import User
from app.utils.security import TokenManager

SessionDep = Annotated[AsyncSession, Depends(get_session)]


async def get_current_user(
    request: Request,
    session: SessionDep,
    token: Annotated[str | None, Depends(get_credentials_from_request)],
) -> User:
    """Require valid JWT and return User. Raises AuthError subclasses. Supports Bearer or Cookie."""
    if not token:
        raise NotAuthenticatedError()
    user_id = TokenManager().decode(token, TokenType.ACCESS)
    if not user_id:
        raise InvalidTokenError()
    result = await session.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise UserNotFoundError()
    if not user.is_active:
        raise UserDeactivatedError()
    return user


async def get_current_user_optional(
    session: SessionDep,
    token: Annotated[str | None, Depends(get_credentials_from_request)],
) -> User | None:
    """Return User if valid JWT, else None. Use for optional auth. Supports Bearer or Cookie."""
    if not token:
        return None
    user_id = TokenManager().decode(token, TokenType.ACCESS)
    if not user_id:
        return None
    result = await session.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    return user if user and user.is_active else None
