"""Pydantic schemas for Activity REST API."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.enums.activity import ActivityStatus, ActivityType


class ActivityBase(BaseModel):
    organization_id: str
    type: ActivityType
    name: str = Field(..., max_length=255)
    slug: str = Field(..., max_length=255)
    status: ActivityStatus = ActivityStatus.ACTIVE


class ActivityCreate(ActivityBase):
    pass


class ActivityUpdate(BaseModel):
    name: str | None = Field(None, max_length=255)
    slug: str | None = Field(None, max_length=255)
    status: ActivityStatus | None = None


class ActivityRead(BaseModel):
    id: int
    organization_id: str
    type: ActivityType
    name: str
    slug: str
    status: ActivityStatus
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
