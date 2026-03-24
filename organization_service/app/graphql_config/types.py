"""GraphQL types — Organization, Activity, enums."""

from datetime import datetime
from enum import Enum

import strawberry

from app.enums.activity import ActivityStatus, ActivityType
from app.models.activity import Activity
from app.models.organization import Organization


# ─── Enums ───────────────────────────────────────────────────────────────────

@strawberry.enum(description="Activity type — Practice, Assessment, Interview, Contest")
class ActivityTypeEnum(Enum):
    PRACTICE = "PRACTICE"
    ASSESSMENT = "ASSESSMENT"
    INTERVIEW = "INTERVIEW"
    CONTEST = "CONTEST"


@strawberry.enum(description="Activity status")
class ActivityStatusEnum(Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    DRAFT = "DRAFT"


@strawberry.type(description="Health check response")
class HealthInfo:
    status: str
    service: str


# ─── Types ───────────────────────────────────────────────────────────────────

@strawberry.type(description="Organization — Individual, Institute, College, Company")
class OrganizationType:
    id: str
    name: str
    slug: str
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_db(cls, o: Organization) -> "OrganizationType":
        return cls(
            id=o.id,
            name=o.name,
            slug=o.slug,
            created_at=o.created_at,
            updated_at=o.updated_at,
        )


@strawberry.type(description="Activity — Practice, Assessment, Interview, Contest")
class ActivityTypeStrawberry:
    id: int
    organization_id: str
    type: ActivityTypeEnum
    name: str
    slug: str
    status: ActivityStatusEnum
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_db(cls, a: Activity) -> "ActivityTypeStrawberry":
        return cls(
            id=a.id,
            organization_id=a.organization_id,
            type=ActivityTypeEnum(a.type.value),
            name=a.name,
            slug=a.slug,
            status=ActivityStatusEnum(a.status.value),
            created_at=a.created_at,
            updated_at=a.updated_at,
        )


# ─── Inputs ───────────────────────────────────────────────────────────────────

@strawberry.input(description="Create organization")
class CreateOrganizationInput:
    name: str
    slug: str


@strawberry.input(description="Update organization")
class UpdateOrganizationInput:
    name: str | None = None
    slug: str | None = None


@strawberry.input(description="Create activity")
class CreateActivityInput:
    organization_id: str
    type: ActivityTypeEnum
    name: str
    slug: str
    status: ActivityStatusEnum = ActivityStatusEnum.ACTIVE


@strawberry.input(description="Update activity")
class UpdateActivityInput:
    name: str | None = None
    slug: str | None = None
    status: ActivityStatusEnum | None = None


# ─── Org Flow Enums ──────────────────────────────────────────────────────────

@strawberry.enum(description="Member role")
class MemberRoleEnum(Enum):
    OWNER = "OWNER"
    ADMIN = "ADMIN"
    RECRUITER = "RECRUITER"
    INTERVIEWER = "INTERVIEWER"


@strawberry.enum(description="Question type")
class QuestionTypeEnum(Enum):
    CODING = "CODING"
    MCQ = "MCQ"
    SQL = "SQL"


# ─── Org Flow Types ───────────────────────────────────────────────────────────

@strawberry.type(description="Organization member")
class OrganizationMemberType:
    id: int
    organization_id: str
    user_id: str | None
    role: str
    created_at: datetime

    @classmethod
    def from_db(cls, m) -> "OrganizationMemberType":
        return cls(
            id=m.id,
            organization_id=m.organization_id,
            user_id=m.user_id,
            role=m.role.value,
            created_at=m.created_at,
        )


@strawberry.type(description="Member invitation")
class MemberInvitationType:
    id: int
    organization_id: str
    email: str
    role: str
    token: str
    invited_at: datetime
    expires_at: datetime
    status: str

    @classmethod
    def from_db(cls, i) -> "MemberInvitationType":
        return cls(
            id=i.id,
            organization_id=i.organization_id,
            email=i.email,
            role=i.role.value,
            token=i.token,
            invited_at=i.invited_at,
            expires_at=i.expires_at,
            status=i.status.value,
        )


@strawberry.type(description="Assessment")
class AssessmentType:
    id: int
    organization_id: str
    name: str
    slug: str
    description: str | None
    duration_minutes: int
    status: str
    created_at: datetime

    @classmethod
    def from_db(cls, a) -> "AssessmentType":
        return cls(
            id=a.id,
            organization_id=a.organization_id,
            name=a.name,
            slug=a.slug,
            description=a.description,
            duration_minutes=a.duration_minutes,
            status=a.status,
            created_at=a.created_at,
        )


@strawberry.type(description="Question (Coding, MCQ, SQL)")
class QuestionTypeStrawberry:
    id: int
    assessment_id: int
    type: str
    title: str
    content: str
    sort_order: int
    max_score: int

    @classmethod
    def from_db(cls, q) -> "QuestionTypeStrawberry":
        return cls(
            id=q.id,
            assessment_id=q.assessment_id,
            type=q.type.value,
            title=q.title,
            content=q.content,
            sort_order=q.sort_order,
            max_score=q.max_score,
        )


@strawberry.type(description="Candidate invitation")
class CandidateInvitationType:
    id: int
    assessment_id: int
    email: str
    invited_at: datetime
    expires_at: datetime
    status: str

    @classmethod
    def from_db(cls, i) -> "CandidateInvitationType":
        return cls(
            id=i.id,
            assessment_id=i.assessment_id,
            email=i.email,
            invited_at=i.invited_at,
            expires_at=i.expires_at,
            status=i.status.value,
        )


@strawberry.type(description="Test attempt")
class TestAttemptType:
    id: int
    assessment_id: int
    candidate_email: str
    started_at: datetime
    ended_at: datetime | None
    status: str

    @classmethod
    def from_db(cls, t) -> "TestAttemptType":
        return cls(
            id=t.id,
            assessment_id=t.assessment_id,
            candidate_email=t.candidate_email,
            started_at=t.started_at,
            ended_at=t.ended_at,
            status=t.status.value,
        )


@strawberry.type(description="Attempt result / report")
class AttemptResultType:
    id: int
    attempt_id: int
    total_score: int
    max_score: int
    percentage: float
    rank: int | None

    @classmethod
    def from_db(cls, r) -> "AttemptResultType":
        return cls(
            id=r.id,
            attempt_id=r.attempt_id,
            total_score=r.total_score,
            max_score=r.max_score,
            percentage=r.percentage,
            rank=r.rank,
        )


# ─── Org Flow Inputs ───────────────────────────────────────────────────────────

@strawberry.input(description="Create assessment")
class CreateAssessmentInput:
    organization_id: str
    name: str
    slug: str
    description: str | None = None
    duration_minutes: int = 60
    status: str = "DRAFT"


@strawberry.input(description="Add question")
class CreateQuestionInput:
    assessment_id: int
    type: QuestionTypeEnum
    title: str
    content: str
    options: str | None = None  # JSON string for MCQ
    correct_answer: str | None = None
    sort_order: int = 0
    max_score: int = 10


@strawberry.input(description="Invite member")
class InviteMemberInput:
    organization_id: str
    email: str
    role: MemberRoleEnum = MemberRoleEnum.RECRUITER


@strawberry.input(description="Invite candidate")
class InviteCandidateInput:
    assessment_id: int
    email: str


@strawberry.input(description="Start attempt")
class StartAttemptInput:
    assessment_id: int
    candidate_email: str
    user_id: str | None = None
