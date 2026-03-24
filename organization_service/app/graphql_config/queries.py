"""GraphQL queries — organizations, activities."""

import strawberry
from sqlalchemy import select, func

from app.core.config import get_config
from app.enums.activity import ActivityType
from app.graphql_config.context import GraphQLContext
from app.graphql_config.types import (
    ActivityTypeEnum,
    ActivityTypeStrawberry,
    AssessmentType,
    AttemptResultType,
    CandidateInvitationType,
    HealthInfo,
    MemberInvitationType,
    OrganizationMemberType,
    OrganizationType,
    QuestionTypeStrawberry,
    TestAttemptType,
)
from app.models.activity import Activity
from app.models.assessment import Assessment
from app.models.attempt_result import AttemptResult
from app.models.candidate_invitation import CandidateInvitation
from app.models.member_invitation import MemberInvitation
from app.models.organization import Organization
from app.models.organization_member import OrganizationMember
from app.models.question import Question
from app.models.test_attempt import TestAttempt


@strawberry.type(description="Paginated organizations")
class OrganizationConnection:
    items: list[OrganizationType]
    total: int


@strawberry.type(description="Paginated activities")
class ActivityConnection:
    items: list[ActivityTypeStrawberry]
    total: int


@strawberry.type(description="Root Query")
class Query:
    @strawberry.field(description="Health check")
    async def health(self) -> HealthInfo:
        cfg = get_config()
        return HealthInfo(status="ok", service=cfg.app_name)

    @strawberry.field(description="List organizations with optional pagination")
    async def organizations(
        self,
        info: strawberry.Info[GraphQLContext, None],
        limit: int = 20,
        offset: int = 0,
    ) -> OrganizationConnection:
        ctx = info.context
        r = await ctx.session.execute(
            select(func.count()).select_from(Organization)
        )
        total = r.scalar() or 0
        result = await ctx.session.execute(
            select(Organization).offset(offset).limit(limit).order_by(Organization.id)
        )
        rows = result.scalars().all()
        return OrganizationConnection(
            items=[OrganizationType.from_db(o) for o in rows],
            total=total,
        )

    @strawberry.field(description="Get organization by id or slug")
    async def organization(
        self,
        info: strawberry.Info[GraphQLContext, None],
        id: int | None = None,
        slug: str | None = None,
    ) -> OrganizationType | None:
        if id is None and slug is None:
            return None
        ctx = info.context
        q = select(Organization)
        if id is not None:
            q = q.where(Organization.id == id)
        else:
            q = q.where(Organization.slug == slug)
        result = await ctx.session.execute(q)
        row = result.scalar_one_or_none()
        return OrganizationType.from_db(row) if row else None

    @strawberry.field(description="List activities for an organization, optionally by type")
    async def activities(
        self,
        info: strawberry.Info[GraphQLContext, None],
        organization_id: str,
        type: ActivityTypeEnum | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> ActivityConnection:
        ctx = info.context
        base = select(Activity).where(Activity.organization_id == organization_id)
        if type is not None:
            base = base.where(Activity.type == ActivityType(type.value))
        count_q = select(func.count()).select_from(base.subquery())
        r = await ctx.session.execute(count_q)
        total = r.scalar() or 0
        result = await ctx.session.execute(
            base.offset(offset).limit(limit).order_by(Activity.id)
        )
        rows = result.scalars().all()
        return ActivityConnection(
            items=[ActivityTypeStrawberry.from_db(a) for a in rows],
            total=total,
        )

    @strawberry.field(description="Get activity by id")
    async def activity(
        self,
        info: strawberry.Info[GraphQLContext, None],
        id: int,
    ) -> ActivityTypeStrawberry | None:
        ctx = info.context
        result = await ctx.session.execute(select(Activity).where(Activity.id == id))
        row = result.scalar_one_or_none()
        return ActivityTypeStrawberry.from_db(row) if row else None

    # ─── Org Flow queries ─────────────────────────────────────────────────────

    @strawberry.field(description="List org members")
    async def organization_members(
        self,
        info: strawberry.Info[GraphQLContext, None],
        organization_id: str,
    ) -> list[OrganizationMemberType]:
        ctx = info.context
        result = await ctx.session.execute(
            select(OrganizationMember).where(OrganizationMember.organization_id == organization_id)
        )
        return [OrganizationMemberType.from_db(m) for m in result.scalars().all()]

    @strawberry.field(description="List member invitations")
    async def member_invitations(
        self,
        info: strawberry.Info[GraphQLContext, None],
        organization_id: str,
    ) -> list[MemberInvitationType]:
        ctx = info.context
        result = await ctx.session.execute(
            select(MemberInvitation).where(MemberInvitation.organization_id == organization_id)
        )
        return [MemberInvitationType.from_db(i) for i in result.scalars().all()]

    @strawberry.field(description="List assessments")
    async def assessments(
        self,
        info: strawberry.Info[GraphQLContext, None],
        organization_id: str,
    ) -> list[AssessmentType]:
        ctx = info.context
        result = await ctx.session.execute(
            select(Assessment).where(Assessment.organization_id == organization_id)
        )
        return [AssessmentType.from_db(a) for a in result.scalars().all()]

    @strawberry.field(description="Get assessment")
    async def assessment(
        self,
        info: strawberry.Info[GraphQLContext, None],
        id: int,
    ) -> AssessmentType | None:
        ctx = info.context
        result = await ctx.session.execute(select(Assessment).where(Assessment.id == id))
        row = result.scalar_one_or_none()
        return AssessmentType.from_db(row) if row else None

    @strawberry.field(description="List questions")
    async def questions(
        self,
        info: strawberry.Info[GraphQLContext, None],
        assessment_id: int,
    ) -> list[QuestionTypeStrawberry]:
        ctx = info.context
        result = await ctx.session.execute(
            select(Question).where(Question.assessment_id == assessment_id).order_by(Question.sort_order)
        )
        return [QuestionTypeStrawberry.from_db(q) for q in result.scalars().all()]

    @strawberry.field(description="List candidate invitations")
    async def candidate_invitations(
        self,
        info: strawberry.Info[GraphQLContext, None],
        assessment_id: int,
    ) -> list[CandidateInvitationType]:
        ctx = info.context
        result = await ctx.session.execute(
            select(CandidateInvitation).where(CandidateInvitation.assessment_id == assessment_id)
        )
        return [CandidateInvitationType.from_db(i) for i in result.scalars().all()]

    @strawberry.field(description="List test attempts")
    async def test_attempts(
        self,
        info: strawberry.Info[GraphQLContext, None],
        assessment_id: int,
    ) -> list[TestAttemptType]:
        ctx = info.context
        result = await ctx.session.execute(
            select(TestAttempt).where(TestAttempt.assessment_id == assessment_id).order_by(TestAttempt.started_at.desc())
        )
        return [TestAttemptType.from_db(t) for t in result.scalars().all()]

    @strawberry.field(description="Get attempt result / report")
    async def attempt_result(
        self,
        info: strawberry.Info[GraphQLContext, None],
        attempt_id: int,
    ) -> AttemptResultType | None:
        ctx = info.context
        result = await ctx.session.execute(select(AttemptResult).where(AttemptResult.attempt_id == attempt_id))
        row = result.scalar_one_or_none()
        return AttemptResultType.from_db(row) if row else None
