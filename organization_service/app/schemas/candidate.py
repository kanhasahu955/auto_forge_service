"""Pydantic schemas for candidate invitations and attempts."""

from datetime import datetime

from pydantic import BaseModel, Field


class CandidateInvitationCreate(BaseModel):
    email: str = Field(..., max_length=255)


class CandidateInvitationRead(BaseModel):
    id: int
    assessment_id: int
    email: str
    token: str
    invited_at: datetime
    expires_at: datetime
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class TestAttemptCreate(BaseModel):
    candidate_email: str = Field(..., max_length=255)
    user_id: str | None = None


class TestAttemptRead(BaseModel):
    id: int
    assessment_id: int
    candidate_email: str
    user_id: str | None
    started_at: datetime
    ended_at: datetime | None
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class QuestionSubmissionCreate(BaseModel):
    question_id: int
    answer: str | None = None


class QuestionSubmissionRead(BaseModel):
    id: int
    attempt_id: int
    question_id: int
    answer: str | None
    submitted_at: datetime | None
    evaluated_at: datetime | None
    score: int | None
    feedback: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class AttemptResultRead(BaseModel):
    id: int
    attempt_id: int
    total_score: int
    max_score: int
    percentage: float
    rank: int | None
    created_at: datetime

    model_config = {"from_attributes": True}
