"""GraphQL mutations — create/update organization, activity, org flow."""

from datetime import datetime, timedelta

import strawberry
from sqlalchemy import select

from app.enums.activity import ActivityStatus, ActivityType
from app.enums.member import MemberRole
from app.enums.question import AttemptStatus, QuestionType
from app.graphql_config.context import GraphQLContext
from app.graphql_config.types import (
    ActivityTypeStrawberry,
    AssessmentType,
    CandidateInvitationType,
    CreateActivityInput,
    CreateAssessmentInput,
    CreateOrganizationInput,
    CreateQuestionInput,
    InviteCandidateInput,
    InviteMemberInput,
    MemberInvitationType,
    OrganizationMemberType,
    OrganizationType,
    QuestionTypeStrawberry,
    StartAttemptInput,
    TestAttemptType,
    UpdateActivityInput,
    UpdateOrganizationInput,
)
from app.models.activity import Activity
from app.models.assessment import Assessment
from app.models.candidate_invitation import CandidateInvitation
from app.models.member_invitation import MemberInvitation
from app.models.organization import Organization
from app.models.organization_member import OrganizationMember
from app.models.question import Question
from app.models.test_attempt import TestAttempt
from app.utils.tokens import generate_invitation_token


@strawberry.type(description="Root Mutation")
class Mutation:
    @strawberry.mutation(description="Create organization")
    async def create_organization(
        self,
        info: strawberry.Info[GraphQLContext, None],
        input: CreateOrganizationInput,
    ) -> OrganizationType:
        ctx = info.context
        org = Organization(
            name=input.name,
            slug=input.slug,
        )
        ctx.session.add(org)
        await ctx.session.flush()
        await ctx.session.refresh(org)
        return OrganizationType.from_db(org)

    @strawberry.mutation(description="Update organization")
    async def update_organization(
        self,
        info: strawberry.Info[GraphQLContext, None],
        id: str,
        input: UpdateOrganizationInput,
    ) -> OrganizationType | None:
        ctx = info.context
        result = await ctx.session.execute(
            select(Organization).where(Organization.id == id)
        )
        org = result.scalar_one_or_none()
        if not org:
            return None
        if input.name is not None:
            org.name = input.name
        if input.slug is not None:
            org.slug = input.slug
        await ctx.session.flush()
        await ctx.session.refresh(org)
        return OrganizationType.from_db(org)

    @strawberry.mutation(description="Create activity (Practice, Assessment, Interview, Contest)")
    async def create_activity(
        self,
        info: strawberry.Info[GraphQLContext, None],
        input: CreateActivityInput,
    ) -> ActivityTypeStrawberry:
        ctx = info.context
        activity = Activity(
            organization_id=input.organization_id,
            type=ActivityType(input.type.value),
            name=input.name,
            slug=input.slug,
            status=ActivityStatus(input.status.value),
        )
        ctx.session.add(activity)
        await ctx.session.flush()
        await ctx.session.refresh(activity)
        return ActivityTypeStrawberry.from_db(activity)

    @strawberry.mutation(description="Update activity")
    async def update_activity(
        self,
        info: strawberry.Info[GraphQLContext, None],
        id: int,
        input: UpdateActivityInput,
    ) -> ActivityTypeStrawberry | None:
        ctx = info.context
        result = await ctx.session.execute(
            select(Activity).where(Activity.id == id)
        )
        activity = result.scalar_one_or_none()
        if not activity:
            return None
        if input.name is not None:
            activity.name = input.name
        if input.slug is not None:
            activity.slug = input.slug
        if input.status is not None:
            activity.status = ActivityStatus(input.status.value)
        await ctx.session.flush()
        await ctx.session.refresh(activity)
        return ActivityTypeStrawberry.from_db(activity)

    # ─── Org Flow mutations ───────────────────────────────────────────────────

    @strawberry.mutation(description="Add org member")
    async def add_member(
        self,
        info: strawberry.Info[GraphQLContext, None],
        organization_id: str,
        user_id: str | None = None,
        role: str = "RECRUITER",
    ) -> OrganizationMemberType:
        ctx = info.context
        member = OrganizationMember(
            organization_id=organization_id,
            user_id=user_id,
            role=MemberRole(role),
        )
        ctx.session.add(member)
        await ctx.session.flush()
        await ctx.session.refresh(member)
        return OrganizationMemberType.from_db(member)

    @strawberry.mutation(description="Invite team member by email")
    async def invite_member(
        self,
        info: strawberry.Info[GraphQLContext, None],
        input: InviteMemberInput,
    ) -> MemberInvitationType:
        ctx = info.context
        token = generate_invitation_token()
        expires_at = datetime.now() + timedelta(days=7)
        inv = MemberInvitation(
            organization_id=input.organization_id,
            email=input.email,
            role=MemberRole(input.role.value),
            token=token,
            expires_at=expires_at,
        )
        ctx.session.add(inv)
        await ctx.session.flush()
        await ctx.session.refresh(inv)
        return MemberInvitationType.from_db(inv)

    @strawberry.mutation(description="Create assessment")
    async def create_assessment(
        self,
        info: strawberry.Info[GraphQLContext, None],
        input: CreateAssessmentInput,
    ) -> AssessmentType:
        ctx = info.context
        assessment = Assessment(
            organization_id=input.organization_id,
            name=input.name,
            slug=input.slug,
            description=input.description,
            duration_minutes=input.duration_minutes,
            status=input.status,
        )
        ctx.session.add(assessment)
        await ctx.session.flush()
        await ctx.session.refresh(assessment)
        return AssessmentType.from_db(assessment)

    @strawberry.mutation(description="Add question (Coding, MCQ, SQL)")
    async def add_question(
        self,
        info: strawberry.Info[GraphQLContext, None],
        input: CreateQuestionInput,
    ) -> QuestionTypeStrawberry:
        ctx = info.context
        options = None
        if input.options:
            import json
            try:
                options = json.loads(input.options)
            except json.JSONDecodeError:
                pass
        q = Question(
            assessment_id=input.assessment_id,
            type=QuestionType(input.type.value),
            title=input.title,
            content=input.content,
            options=options,
            correct_answer=input.correct_answer,
            sort_order=input.sort_order,
            max_score=input.max_score,
        )
        ctx.session.add(q)
        await ctx.session.flush()
        await ctx.session.refresh(q)
        return QuestionTypeStrawberry.from_db(q)

    @strawberry.mutation(description="Invite candidate")
    async def invite_candidate(
        self,
        info: strawberry.Info[GraphQLContext, None],
        input: InviteCandidateInput,
    ) -> CandidateInvitationType:
        ctx = info.context
        token = generate_invitation_token()
        expires_at = datetime.now() + timedelta(days=14)
        inv = CandidateInvitation(
            assessment_id=input.assessment_id,
            email=input.email,
            token=token,
            expires_at=expires_at,
        )
        ctx.session.add(inv)
        await ctx.session.flush()
        await ctx.session.refresh(inv)
        return CandidateInvitationType.from_db(inv)

    @strawberry.mutation(description="Start test attempt")
    async def start_attempt(
        self,
        info: strawberry.Info[GraphQLContext, None],
        input: StartAttemptInput,
    ) -> TestAttemptType:
        ctx = info.context
        attempt = TestAttempt(
            assessment_id=input.assessment_id,
            candidate_email=input.candidate_email,
            user_id=input.user_id,
            status=AttemptStatus.IN_PROGRESS,
        )
        ctx.session.add(attempt)
        await ctx.session.flush()
        await ctx.session.refresh(attempt)
        return TestAttemptType.from_db(attempt)
