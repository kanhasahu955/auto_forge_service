"""Reusable schemas aligned with SQL models — single source of truth for API."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.enums.user_role import UserRole


# ─── User (model: User) ──────────────────────────────────────────────────────

class UserBase(BaseModel):
    """Shared user fields — reused by Create and Response."""

    email: str = Field(..., description="User email")
    name: str = Field(..., description="Display name")
    role: str = Field(..., description="User role: super_admin, org_admin, recruiter, interviewer, trainer, student, candidate, reviewer")
    tenant_id: str | None = Field(None, description="Organization/tenant ID")


class UserResponseSchema(UserBase):
    """User API response — maps from SQL User model (from_attributes)."""

    id: str = Field(..., description="Unique user ID (UUID)")
    is_active: bool = Field(..., description="Whether the account is active")
    email_verified: bool = Field(..., description="Whether email is verified")
    created_at: datetime = Field(..., description="Account creation timestamp")

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
        json_schema_extra={
            "examples": [{
                "id": "uuid",
                "email": "user@example.com",
                "name": "John Doe",
                "tenant_id": None,
                "role": UserRole.STUDENT.value,
                "is_active": True,
                "email_verified": False,
                "created_at": "2024-01-15T10:00:00Z",
            }]
        },
    )
