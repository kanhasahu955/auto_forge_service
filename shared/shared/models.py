"""Canonical domain models — shared across services."""
from datetime import datetime
from enum import Enum
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


# ── Enums ──
class Difficulty(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class QuestionType(str, Enum):
    """Question types: coding, SQL, mcq, debugging, project, system_design."""
    CODING = "coding"          # DSA, algorithms, data structures
    SQL = "sql"               # joins, aggregation
    MCQ = "mcq"               # language fundamentals
    DEBUG = "debug"           # fix broken code
    PROJECT = "project"       # build API, fix UI bug
    SYSTEM_DESIGN = "system_design"  # architecture answer


class CodingSubType(str, Enum):
    DSA = "dsa"
    ALGORITHMS = "algorithms"
    DATA_STRUCTURES = "data_structures"


class SQLSubType(str, Enum):
    JOINS = "joins"
    AGGREGATION = "aggregation"


class AttemptStatus(str, Enum):
    DRAFT = "draft"
    IN_PROGRESS = "in_progress"
    SUBMITTED = "submitted"
    AUTO_SUBMITTED = "auto_submitted"
    EVALUATING = "evaluating"
    COMPLETED = "completed"


class ExecutionStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    PASSED = "passed"
    FAILED = "failed"
    TIMEOUT = "timeout"
    ERROR = "error"


# ── Base ──
class TenantBase(BaseModel):
    name: str
    slug: str
    plan_id: str | None = None


class UserBase(BaseModel):
    email: str
    name: str
    tenant_id: str | None = None


class QuestionBase(BaseModel):
    title: str
    type: QuestionType = QuestionType.CODING
    difficulty: Difficulty = Difficulty.MEDIUM
    tags: list[str] = []
    is_public: bool = True


class AssessmentBase(BaseModel):
    title: str
    tenant_id: str
    duration_minutes: int
    deadline: datetime | None = None
    allow_resume: bool = True


class AttemptBase(BaseModel):
    assessment_id: str
    user_id: str
    status: AttemptStatus = AttemptStatus.DRAFT
    started_at: datetime | None = None
    submitted_at: datetime | None = None


class ExecutionJobBase(BaseModel):
    submission_id: str
    language: str
    source_code: str
    test_case_ids: list[str] = []
