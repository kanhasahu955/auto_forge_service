"""Pydantic schemas for members and invitations."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.enums.member import MemberRole


class OrganizationMemberBase(BaseModel):
    organization_id: str
    user_id: str | None = None
    role: MemberRole = MemberRole.RECRUITER


class OrganizationMemberCreate(OrganizationMemberBase):
    pass


class OrganizationMemberRead(BaseModel):
    id: int
    organization_id: str
    user_id: str | None
    role: MemberRole
    invited_email: str | None
    invited_at: datetime | None
    accepted_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class MemberInvitationCreate(BaseModel):
    email: str = Field(..., max_length=255)
    role: MemberRole = MemberRole.RECRUITER


class MemberInvitationRead(BaseModel):
    id: int
    organization_id: str
    email: str
    role: MemberRole
    token: str
    invited_at: datetime
    expires_at: datetime
    status: str
    accepted_at: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}
