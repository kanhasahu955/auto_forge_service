"""User service — business logic layer (OOP)."""
from app.core.security import create_access_token
from app.core.exceptions import NotFoundError, ValidationError
from app.modules.users.repository import (
    UserRepository,
    InMemoryUserRepository,
    verify_password,
)
from app.modules.users.schema import UserCreate, UserLogin, UserResponse, TokenResponse


class UserService:
    """User domain service."""

    def __init__(self, repository: UserRepository | None = None) -> None:
        self._repo = repository or InMemoryUserRepository()

    async def create_user(self, data: UserCreate) -> UserResponse:
        """Register new user."""
        existing = await self._repo.get_by_email(data.email)
        if existing:
            raise ValidationError("Email already registered")
        record = await self._repo.create(data)
        return UserResponse(id=record["id"], email=record["email"], name=record["name"])

    async def get_user(self, user_id: str) -> UserResponse:
        """Get user by ID."""
        record = await self._repo.get_by_id(user_id)
        if not record:
            raise NotFoundError("User not found")
        return UserResponse(id=record["id"], email=record["email"], name=record["name"])

    async def login(self, data: UserLogin) -> TokenResponse:
        """Authenticate and return JWT."""
        # Need raw record with password_hash
        raw = await self._repo.get_by_email_with_password(data.email)
        if not raw or not verify_password(data.password, raw.get("password_hash", "")):
            raise NotFoundError("Invalid credentials")
        token = create_access_token(sub=raw["id"])
        return TokenResponse(access_token=token)
