"""Pydantic schemas for Question (Coding, MCQ, SQL)."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.enums.question import QuestionType


class QuestionBase(BaseModel):
    type: QuestionType
    title: str = Field(..., max_length=255)
    content: str
    options: dict | None = None
    correct_answer: str | None = None
    metadata_: dict | None = Field(None, alias="metadata")
    sort_order: int = 0
    max_score: int = 10


class QuestionCreate(QuestionBase):
    assessment_id: int


class QuestionUpdate(BaseModel):
    title: str | None = Field(None, max_length=255)
    content: str | None = None
    options: dict | None = None
    correct_answer: str | None = None
    metadata_: dict | None = Field(None, alias="metadata")
    sort_order: int | None = None
    max_score: int | None = None


class QuestionRead(BaseModel):
    id: int
    assessment_id: int
    type: QuestionType
    title: str
    content: str
    options: dict | None
    correct_answer: str | None
    sort_order: int
    max_score: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
