"""User schemas — request/response validation."""
from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    """Create user request."""

    email: EmailStr
    name: str = Field(min_length=1, max_length=200)
    password: str = Field(min_length=8, max_length=128)


class UserResponse(BaseModel):
    """User response (no sensitive fields)."""

    id: str
    email: str
    name: str


class UserLogin(BaseModel):
    """Login request."""

    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """JWT token response."""

    access_token: str
    token_type: str = "bearer"
