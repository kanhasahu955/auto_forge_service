"""Request body schemas — validation using constants and request validators."""

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.constants.validation import MAX_PASSWORD_LENGTH, MIN_PASSWORD_LENGTH
from app.enums.user_role import UserRole
from app.utils.request_validators import (
    email_normalized,
    name_sanitized,
    no_sql_injection,
    password_length,
)


class RegisterRequest(BaseModel):
    """Register (signup) request body."""

    email: EmailStr = Field(..., description="Valid email address")
    password: str = Field(..., min_length=MIN_PASSWORD_LENGTH, max_length=MAX_PASSWORD_LENGTH, description="Password (min 8 chars)")
    name: str = Field(..., min_length=1, max_length=255, description="Full name")
    role: UserRole = Field(default=UserRole.STUDENT, description="Role: super_admin, org_admin, recruiter, interviewer, trainer, student, candidate, reviewer")

    model_config = {"json_schema_extra": {"examples": [{"email": "john@example.com", "password": "SecurePass123", "name": "John Doe", "role": "student"}]}}

    @field_validator("email", mode="before")
    @classmethod
    def email_valid(cls, v: str) -> str:
        return email_normalized(str(v))

    @field_validator("name", mode="before")
    @classmethod
    def name_valid(cls, v: str) -> str:
        return name_sanitized(str(v))

    @field_validator("password")
    @classmethod
    def password_valid(cls, v: str) -> str:
        return password_length(v)

    @field_validator("name", "email")
    @classmethod
    def no_injection(cls, v: str) -> str:
        return no_sql_injection(v)


class LoginRequest(BaseModel):
    """Login request body."""

    email: EmailStr = Field(..., description="User email")
    password: str = Field(..., description="User password")

    model_config = {"json_schema_extra": {"examples": [{"email": "john@example.com", "password": "SecurePass123"}]}}

    @field_validator("email", mode="before")
    @classmethod
    def email_valid(cls, v: str) -> str:
        return email_normalized(str(v))

    @field_validator("email")
    @classmethod
    def no_injection(cls, v: str) -> str:
        return no_sql_injection(v)


class PasswordResetRequest(BaseModel):
    """Request password reset."""

    email: EmailStr

    @field_validator("email", mode="before")
    @classmethod
    def email_valid(cls, v: str) -> str:
        return email_normalized(str(v))


class RefreshTokenRequest(BaseModel):
    """Refresh token request body."""

    refresh_token: str = Field(..., description="Refresh token from login response")

    model_config = {"json_schema_extra": {"examples": [{"refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."}]}}


class ChangePasswordRequest(BaseModel):
    """Change password (requires current password)."""

    current_password: str
    new_password: str = Field(..., min_length=MIN_PASSWORD_LENGTH, max_length=MAX_PASSWORD_LENGTH)

    @field_validator("new_password")
    @classmethod
    def new_password_valid(cls, v: str) -> str:
        return password_length(v)
