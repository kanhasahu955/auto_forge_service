"""User routes — single route per action, isolated."""
from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.dependencies import get_current_user
from app.core.security import TokenData
from app.modules.users.schema import UserCreate, UserResponse, UserLogin, TokenResponse
from app.modules.users.service import UserService

router = APIRouter(prefix="/users", tags=["users"])
_service = UserService()


@router.post("/register", response_model=UserResponse)
async def register(data: UserCreate) -> UserResponse:
    """Register a new user."""
    return await _service.create_user(data)


@router.post("/login", response_model=TokenResponse)
async def login(data: UserLogin) -> TokenResponse:
    """Authenticate and get access token."""
    return await _service.login(data)


@router.get("/me", response_model=UserResponse)
async def get_me(user: Annotated[TokenData, Depends(get_current_user)]) -> UserResponse:
    """Get current authenticated user."""
    return await _service.get_user(user.sub)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: str) -> UserResponse:
    """Get user by ID (public profile)."""
    return await _service.get_user(user_id)
