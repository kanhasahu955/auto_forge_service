"""GraphQL types — Strawberry type definitions."""

from datetime import datetime
from enum import Enum

import strawberry

from app.models.user import User


# Strawberry uses ISO format for datetime by default
@strawberry.type(description="User profile — excludes password")
class UserType:
    id: str
    email: str
    name: str
    tenant_id: str | None
    role: str
    is_active: bool
    email_verified: bool
    created_at: datetime

    @classmethod
    def from_db(cls, user: User) -> "UserType":
        return cls(
            id=user.id,
            email=user.email,
            name=user.name,
            tenant_id=user.tenant_id,
            role=user.role,
            is_active=user.is_active,
            email_verified=user.email_verified,
            created_at=user.created_at,
        )


@strawberry.type(description="JWT access + refresh tokens")
class TokenPayload:
    access_token: str
    refresh_token: str | None = None
    token_type: str = "bearer"
    expires_in: int
    refresh_expires_in: int | None = None


@strawberry.type(description="Health check response")
class HealthInfo:
    status: str
    service: str


@strawberry.enum(description="User role for RBAC")
class UserRoleEnum(Enum):
    SUPER_ADMIN = "super_admin"
    ORG_ADMIN = "org_admin"
    RECRUITER = "recruiter"
    INTERVIEWER = "interviewer"
    TRAINER = "trainer"
    STUDENT = "student"
    CANDIDATE = "candidate"
    REVIEWER = "reviewer"


@strawberry.input(description="Register (signup) input")
class RegisterInput:
    email: str
    password: str
    name: str
    role: UserRoleEnum = UserRoleEnum.STUDENT


@strawberry.input(description="Login input")
class LoginInput:
    email: str
    password: str


@strawberry.input(description="Refresh token input")
class RefreshTokenInput:
    refresh_token: str
