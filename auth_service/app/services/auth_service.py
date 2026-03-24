"""Auth business logic — OOP service, uses exceptions, security, mailing."""

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.enums.token_type import TokenType
from app.enums.user_role import UserRole
from app.exceptions.auth import (
    EmailAlreadyExistsError,
    InvalidCredentialsError,
    InvalidTokenError,
    UserDeactivatedError,
)
from app.models.user import User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from app.services.mail_service import MailService
from app.services.refresh_token_service import store_refresh_token, validate_refresh_token
from app.utils.security import PasswordHasher, TokenManager
from app.utils.validators import validate_name, sanitize_string


class AuthService:
    """Auth service — register, login, token creation."""

    def __init__(
        self,
        password_hasher: PasswordHasher | None = None,
        token_manager: TokenManager | None = None,
        mail_service: MailService | None = None,
    ):
        self._password_hasher = password_hasher or PasswordHasher()
        self._token_manager = token_manager or TokenManager()
        self._mail_service = mail_service or MailService()

    async def register_user(self, session: AsyncSession, req: RegisterRequest) -> User:
        """Create new user. Raises EmailAlreadyExistsError if email exists."""
        # Validate name
        valid, err = validate_name(req.name)
        if not valid:
            from app.exceptions.base import AppException
            from app.enums.error_code import ErrorCode
            raise AppException(err or "Invalid name", status_code=400, code=ErrorCode.VALIDATION_ERROR)

        result = await session.execute(select(User).where(User.email == req.email))
        if result.scalar_one_or_none():
            raise EmailAlreadyExistsError()

        user = User(
            email=req.email,
            hashed_password=self._password_hasher.hash(req.password),
            name=sanitize_string(req.name),
            role=req.role.value,
        )
        session.add(user)
        try:
            await session.flush()
            await session.refresh(user)
        except IntegrityError:
            await session.rollback()
            raise EmailAlreadyExistsError()

        # Optional: send verification email in background (do not block response)
        if self._mail_service.is_enabled:
            import asyncio
            asyncio.create_task(
                self._mail_service.send_verification_email(
                    to=user.email,
                    name=user.name,
                    verification_link=f"https://example.com/verify?token=placeholder",
                )
            )

        return user

    async def authenticate_user(
        self, session: AsyncSession, req: LoginRequest
    ) -> tuple[User, TokenResponse]:
        """Verify credentials and return (user, token). Raises InvalidCredentialsError or UserDeactivatedError."""
        result = await session.execute(select(User).where(User.email == req.email))
        user = result.scalar_one_or_none()
        if not user or not self._password_hasher.verify(req.password, user.hashed_password):
            raise InvalidCredentialsError()
        if not user.is_active:
            raise UserDeactivatedError()

        access_token = self._token_manager.create(subject=user.id, token_type=TokenType.ACCESS)
        refresh_token = self._token_manager.create(subject=user.id, token_type=TokenType.REFRESH)
        await store_refresh_token(user.id, refresh_token)

        token_response = TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=self._token_manager.expires_in_seconds,
            refresh_expires_in=self._token_manager.refresh_expires_in_seconds,
        )
        return user, token_response

    def create_token_response(self, user: User) -> TokenResponse:
        """Create token response for user (used by refresh with Bearer)."""
        access_token = self._token_manager.create(subject=user.id, token_type=TokenType.ACCESS)
        refresh_token = self._token_manager.create(subject=user.id, token_type=TokenType.REFRESH)
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=self._token_manager.expires_in_seconds,
            refresh_expires_in=self._token_manager.refresh_expires_in_seconds,
        )

    async def refresh_by_token(
        self, session: AsyncSession, refresh_token: str
    ) -> tuple[User, TokenResponse]:
        """Validate refresh token, return (user, new tokens). Raises InvalidTokenError."""
        user_id = await validate_refresh_token(refresh_token)
        if not user_id:
            raise InvalidTokenError()
        result = await session.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user or not user.is_active:
            raise InvalidTokenError()
        new_access = self._token_manager.create(subject=user.id, token_type=TokenType.ACCESS)
        new_refresh = self._token_manager.create(subject=user.id, token_type=TokenType.REFRESH)
        await store_refresh_token(user.id, new_refresh)
        return user, TokenResponse(
            access_token=new_access,
            refresh_token=new_refresh,
            expires_in=self._token_manager.expires_in_seconds,
            refresh_expires_in=self._token_manager.refresh_expires_in_seconds,
        )


# Convenience functions for backward compatibility
_default_service = AuthService()


async def register_user(session: AsyncSession, req: RegisterRequest) -> User:
    return await _default_service.register_user(session, req)


async def authenticate_user(session: AsyncSession, req: LoginRequest) -> tuple[User, TokenResponse]:
    return await _default_service.authenticate_user(session, req)


def create_token_response(user: User) -> TokenResponse:
    return _default_service.create_token_response(user)
