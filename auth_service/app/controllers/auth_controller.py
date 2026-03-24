"""Auth controller — register, login, me, refresh. Uses exceptions for error handling."""

from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import SessionDep, get_current_user
from app.models.user import User
from app.schemas.auth import LoginRequest, RefreshTokenRequest, RegisterRequest
from app.services.auth_service import AuthService


_controller_service = AuthService()


async def register(req: RegisterRequest, session: SessionDep) -> User:
    """Register new user with role (student/company/admin)."""
    return await _controller_service.register_user(session, req)


async def login(req: LoginRequest, session: SessionDep):
    """Login — returns access_token + refresh_token."""
    _, token_response = await _controller_service.authenticate_user(session, req)
    return token_response


async def me(user: Annotated[User, Depends(get_current_user)]) -> User:
    """Get current user."""
    return user


async def refresh(user: Annotated[User, Depends(get_current_user)]):
    """Refresh using Bearer token — returns new access + refresh."""
    return _controller_service.create_token_response(user)


async def refresh_by_token(req: RefreshTokenRequest, session: SessionDep):
    """Refresh using refresh_token in body — no auth required."""
    _, token_response = await _controller_service.refresh_by_token(session, req.refresh_token)
    return token_response
