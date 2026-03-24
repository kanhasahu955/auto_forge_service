"""Pydantic schemas for Assessment."""

from datetime import datetime

from pydantic import BaseModel, Field


class AssessmentBase(BaseModel):
    name: str = Field(..., max_length=255)
    slug: str = Field(..., max_length=255)
    description: str | None = None
    duration_minutes: int = 60
    status: str = "DRAFT"


class AssessmentCreate(AssessmentBase):
    organization_id: str


class AssessmentUpdate(BaseModel):
    name: str | None = Field(None, max_length=255)
    slug: str | None = Field(None, max_length=255)
    description: str | None = None
    duration_minutes: int | None = None
    status: str | None = None


class AssessmentRead(BaseModel):
    id: int
    organization_id: str
    name: str
    slug: str
    description: str | None
    duration_minutes: int
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
