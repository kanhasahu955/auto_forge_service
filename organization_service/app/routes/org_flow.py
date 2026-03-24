"""REST routes for Organization Flow — members, assessments, questions, invitations, attempts."""

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.enums.member import InvitationStatus, MemberRole
from app.enums.question import AttemptStatus, QuestionType
from app.models.attempt_result import AttemptResult
from app.models.assessment import Assessment
from app.models.candidate_invitation import CandidateInvitation
from app.models.member_invitation import MemberInvitation
from app.models.organization import Organization
from app.models.organization_member import OrganizationMember
from app.models.question import Question
from app.models.question_submission import QuestionSubmission
from app.models.test_attempt import TestAttempt
from app.schemas.assessment import AssessmentCreate, AssessmentRead, AssessmentUpdate
from app.schemas.candidate import (
    AttemptResultRead,
    CandidateInvitationCreate,
    CandidateInvitationRead,
    QuestionSubmissionCreate,
    QuestionSubmissionRead,
    TestAttemptCreate,
    TestAttemptRead,
)
from app.schemas.member import MemberInvitationCreate, MemberInvitationRead, OrganizationMemberCreate, OrganizationMemberRead
from app.schemas.question import QuestionCreate, QuestionRead, QuestionUpdate
from app.utils.tokens import generate_invitation_token

router = APIRouter(tags=["Organization Flow"])

# ─── Members ──────────────────────────────────────────────────────────────────

@router.get("/{org_id}/members", summary="List org members")
async def list_members(
    org_id: str,
    session: AsyncSession = Depends(get_session),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> dict:
    r = await session.execute(select(func.count()).select_from(OrganizationMember).where(OrganizationMember.organization_id == org_id))
    total = r.scalar() or 0
    result = await session.execute(
        select(OrganizationMember).where(OrganizationMember.organization_id == org_id).offset(offset).limit(limit)
    )
    rows = result.scalars().all()
    return {"items": [OrganizationMemberRead.model_validate(m) for m in rows], "total": total}


@router.post("/{org_id}/members", summary="Add member (or create placeholder for invite)")
async def create_member(
    org_id: str,
    body: OrganizationMemberCreate,
    session: AsyncSession = Depends(get_session),
) -> OrganizationMemberRead:
    if body.organization_id != org_id:
        raise HTTPException(400, "organization_id mismatch")
    member = OrganizationMember(
        organization_id=body.organization_id,
        user_id=body.user_id,
        role=body.role,
    )
    session.add(member)
    await session.flush()
    await session.refresh(member)
    return OrganizationMemberRead.model_validate(member)


# ─── Member Invitations ───────────────────────────────────────────────────────

@router.get("/{org_id}/invitations", summary="List member invitations")
async def list_member_invitations(
    org_id: str,
    session: AsyncSession = Depends(get_session),
    status: InvitationStatus | None = Query(None),
) -> dict:
    q = select(MemberInvitation).where(MemberInvitation.organization_id == org_id)
    if status:
        q = q.where(MemberInvitation.status == status)
    result = await session.execute(q)
    rows = result.scalars().all()
    return {"items": [MemberInvitationRead.model_validate(i) for i in rows]}


@router.post("/{org_id}/invitations", summary="Invite team member by email")
async def invite_member(
    org_id: str,
    body: MemberInvitationCreate,
    session: AsyncSession = Depends(get_session),
) -> MemberInvitationRead:
    token = generate_invitation_token()
    expires_at = datetime.now() + timedelta(days=7)
    inv = MemberInvitation(
        organization_id=org_id,
        email=body.email,
        role=body.role,
        token=token,
        expires_at=expires_at,
    )
    session.add(inv)
    await session.flush()
    await session.refresh(inv)
    return MemberInvitationRead.model_validate(inv)


# ─── Assessments ──────────────────────────────────────────────────────────────

@router.get("/{org_id}/assessments", summary="List assessments")
async def list_assessments(
    org_id: str,
    session: AsyncSession = Depends(get_session),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> dict:
    r = await session.execute(select(func.count()).select_from(Assessment).where(Assessment.organization_id == org_id))
    total = r.scalar() or 0
    result = await session.execute(
        select(Assessment).where(Assessment.organization_id == org_id).offset(offset).limit(limit).order_by(Assessment.id)
    )
    rows = result.scalars().all()
    return {"items": [AssessmentRead.model_validate(a) for a in rows], "total": total}


@router.post("/{org_id}/assessments", summary="Create assessment")
async def create_assessment(
    org_id: str,
    body: AssessmentCreate,
    session: AsyncSession = Depends(get_session),
) -> AssessmentRead:
    if body.organization_id != org_id:
        raise HTTPException(400, "organization_id mismatch")
    assessment = Assessment(
        organization_id=body.organization_id,
        name=body.name,
        slug=body.slug,
        description=body.description,
        duration_minutes=body.duration_minutes,
        status=body.status,
    )
    session.add(assessment)
    await session.flush()
    await session.refresh(assessment)
    return AssessmentRead.model_validate(assessment)


@router.get("/{org_id}/assessments/{assessment_id}", summary="Get assessment")
async def get_assessment(
    org_id: str,
    assessment_id: int,
    session: AsyncSession = Depends(get_session),
) -> AssessmentRead:
    result = await session.execute(
        select(Assessment).where(Assessment.id == assessment_id, Assessment.organization_id == org_id)
    )
    a = result.scalar_one_or_none()
    if not a:
        raise HTTPException(404, "Assessment not found")
    return AssessmentRead.model_validate(a)


@router.patch("/{org_id}/assessments/{assessment_id}", summary="Update assessment")
async def update_assessment(
    org_id: str,
    assessment_id: int,
    body: AssessmentUpdate,
    session: AsyncSession = Depends(get_session),
) -> AssessmentRead:
    result = await session.execute(
        select(Assessment).where(Assessment.id == assessment_id, Assessment.organization_id == org_id)
    )
    a = result.scalar_one_or_none()
    if not a:
        raise HTTPException(404, "Assessment not found")
    if body.name is not None:
        a.name = body.name
    if body.slug is not None:
        a.slug = body.slug
    if body.description is not None:
        a.description = body.description
    if body.duration_minutes is not None:
        a.duration_minutes = body.duration_minutes
    if body.status is not None:
        a.status = body.status
    await session.flush()
    await session.refresh(a)
    return AssessmentRead.model_validate(a)


@router.delete("/{org_id}/assessments/{assessment_id}", summary="Delete assessment")
async def delete_assessment(
    org_id: str,
    assessment_id: int,
    session: AsyncSession = Depends(get_session),
) -> dict:
    result = await session.execute(
        select(Assessment).where(Assessment.id == assessment_id, Assessment.organization_id == org_id)
    )
    a = result.scalar_one_or_none()
    if not a:
        raise HTTPException(404, "Assessment not found")
    await session.delete(a)
    return {"deleted": True, "id": assessment_id}


# ─── Questions ────────────────────────────────────────────────────────────────

@router.get("/{org_id}/assessments/{assessment_id}/questions", summary="List questions")
async def list_questions(
    org_id: str,
    assessment_id: int,
    session: AsyncSession = Depends(get_session),
) -> dict:
    result = await session.execute(
        select(Question).join(Assessment).where(
            Question.assessment_id == assessment_id,
            Assessment.organization_id == org_id,
        ).order_by(Question.sort_order)
    )
    rows = result.scalars().all()
    return {"items": [QuestionRead.model_validate(q) for q in rows]}


@router.post("/{org_id}/assessments/{assessment_id}/questions", summary="Add question")
async def create_question(
    org_id: str,
    assessment_id: int,
    body: QuestionCreate,
    session: AsyncSession = Depends(get_session),
) -> QuestionRead:
    if body.assessment_id != assessment_id:
        raise HTTPException(400, "assessment_id mismatch")
    result = await session.execute(select(Assessment).where(Assessment.id == assessment_id, Assessment.organization_id == org_id))
    if not result.scalar_one_or_none():
        raise HTTPException(404, "Assessment not found")
    q = Question(
        assessment_id=body.assessment_id,
        type=body.type,
        title=body.title,
        content=body.content,
        options=body.options,
        correct_answer=body.correct_answer,
        metadata_=body.metadata_,
        sort_order=body.sort_order,
        max_score=body.max_score,
    )
    session.add(q)
    await session.flush()
    await session.refresh(q)
    return QuestionRead.model_validate(q)


@router.get("/{org_id}/assessments/{assessment_id}/questions/{question_id}", summary="Get question")
async def get_question(
    org_id: str,
    assessment_id: int,
    question_id: int,
    session: AsyncSession = Depends(get_session),
) -> QuestionRead:
    result = await session.execute(
        select(Question).join(Assessment).where(
            Question.id == question_id,
            Question.assessment_id == assessment_id,
            Assessment.organization_id == org_id,
        )
    )
    q = result.scalar_one_or_none()
    if not q:
        raise HTTPException(404, "Question not found")
    return QuestionRead.model_validate(q)


# ─── Candidate Invitations ────────────────────────────────────────────────────

@router.get("/{org_id}/assessments/{assessment_id}/invitations", summary="List candidate invitations")
async def list_candidate_invitations(
    org_id: str,
    assessment_id: int,
    session: AsyncSession = Depends(get_session),
) -> dict:
    result = await session.execute(
        select(CandidateInvitation).join(Assessment).where(
            CandidateInvitation.assessment_id == assessment_id,
            Assessment.organization_id == org_id,
        )
    )
    rows = result.scalars().all()
    return {"items": [CandidateInvitationRead.model_validate(i) for i in rows]}


@router.post("/{org_id}/assessments/{assessment_id}/invitations", summary="Invite candidate")
async def invite_candidate(
    org_id: str,
    assessment_id: int,
    body: CandidateInvitationCreate,
    session: AsyncSession = Depends(get_session),
) -> CandidateInvitationRead:
    result = await session.execute(select(Assessment).where(Assessment.id == assessment_id, Assessment.organization_id == org_id))
    if not result.scalar_one_or_none():
        raise HTTPException(404, "Assessment not found")
    token = generate_invitation_token()
    expires_at = datetime.now() + timedelta(days=14)
    inv = CandidateInvitation(
        assessment_id=assessment_id,
        email=body.email,
        token=token,
        expires_at=expires_at,
    )
    session.add(inv)
    await session.flush()
    await session.refresh(inv)
    return CandidateInvitationRead.model_validate(inv)


# ─── Test Attempts ───────────────────────────────────────────────────────────

@router.get("/{org_id}/assessments/{assessment_id}/attempts", summary="List attempts")
async def list_attempts(
    org_id: str,
    assessment_id: int,
    session: AsyncSession = Depends(get_session),
) -> dict:
    result = await session.execute(
        select(TestAttempt).join(Assessment).where(
            TestAttempt.assessment_id == assessment_id,
            Assessment.organization_id == org_id,
        ).order_by(TestAttempt.started_at.desc())
    )
    rows = result.scalars().all()
    return {"items": [TestAttemptRead.model_validate(t) for t in rows]}


@router.post("/{org_id}/assessments/{assessment_id}/attempts", summary="Start attempt")
async def start_attempt(
    org_id: str,
    assessment_id: int,
    body: TestAttemptCreate,
    session: AsyncSession = Depends(get_session),
) -> TestAttemptRead:
    result = await session.execute(select(Assessment).where(Assessment.id == assessment_id, Assessment.organization_id == org_id))
    if not result.scalar_one_or_none():
        raise HTTPException(404, "Assessment not found")
    attempt = TestAttempt(
        assessment_id=assessment_id,
        candidate_email=body.candidate_email,
        user_id=body.user_id,
        status=AttemptStatus.IN_PROGRESS,
    )
    session.add(attempt)
    await session.flush()
    await session.refresh(attempt)
    return TestAttemptRead.model_validate(attempt)


@router.get("/{org_id}/assessments/{assessment_id}/attempts/{attempt_id}", summary="Get attempt")
async def get_attempt(
    org_id: str,
    assessment_id: int,
    attempt_id: int,
    session: AsyncSession = Depends(get_session),
) -> TestAttemptRead:
    result = await session.execute(
        select(TestAttempt).join(Assessment).where(
            TestAttempt.id == attempt_id,
            TestAttempt.assessment_id == assessment_id,
            Assessment.organization_id == org_id,
        )
    )
    t = result.scalar_one_or_none()
    if not t:
        raise HTTPException(404, "Attempt not found")
    return TestAttemptRead.model_validate(t)


@router.patch("/{org_id}/assessments/{assessment_id}/attempts/{attempt_id}/submit", summary="Submit attempt")
async def submit_attempt(
    org_id: str,
    assessment_id: int,
    attempt_id: int,
    session: AsyncSession = Depends(get_session),
) -> TestAttemptRead:
    result = await session.execute(
        select(TestAttempt).join(Assessment).where(
            TestAttempt.id == attempt_id,
            TestAttempt.assessment_id == assessment_id,
            Assessment.organization_id == org_id,
        )
    )
    t = result.scalar_one_or_none()
    if not t:
        raise HTTPException(404, "Attempt not found")
    t.status = AttemptStatus.SUBMITTED
    t.ended_at = datetime.now()
    await session.flush()
    await session.refresh(t)
    return TestAttemptRead.model_validate(t)


# ─── Question Submissions ─────────────────────────────────────────────────────

@router.get("/{org_id}/assessments/{assessment_id}/attempts/{attempt_id}/submissions", summary="List submissions")
async def list_submissions(
    org_id: str,
    assessment_id: int,
    attempt_id: int,
    session: AsyncSession = Depends(get_session),
) -> dict:
    result = await session.execute(
        select(QuestionSubmission).join(TestAttempt).join(Assessment).where(
            QuestionSubmission.attempt_id == attempt_id,
            TestAttempt.assessment_id == assessment_id,
            Assessment.organization_id == org_id,
        )
    )
    rows = result.scalars().all()
    return {"items": [QuestionSubmissionRead.model_validate(s) for s in rows]}


@router.post("/{org_id}/assessments/{assessment_id}/attempts/{attempt_id}/submissions", summary="Submit answer")
async def create_submission(
    org_id: str,
    assessment_id: int,
    attempt_id: int,
    body: QuestionSubmissionCreate,
    session: AsyncSession = Depends(get_session),
) -> QuestionSubmissionRead:
    result = await session.execute(
        select(TestAttempt).join(Assessment).where(
            TestAttempt.id == attempt_id,
            TestAttempt.assessment_id == assessment_id,
            Assessment.organization_id == org_id,
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(404, "Attempt not found")
    sub = QuestionSubmission(
        attempt_id=attempt_id,
        question_id=body.question_id,
        answer=body.answer,
        submitted_at=datetime.now(),
    )
    session.add(sub)
    await session.flush()
    await session.refresh(sub)
    return QuestionSubmissionRead.model_validate(sub)


# ─── Report / Result ─────────────────────────────────────────────────────────

@router.get("/{org_id}/assessments/{assessment_id}/attempts/{attempt_id}/result", summary="Get attempt result")
async def get_attempt_result(
    org_id: str,
    assessment_id: int,
    attempt_id: int,
    session: AsyncSession = Depends(get_session),
) -> AttemptResultRead:
    result = await session.execute(
        select(AttemptResult).join(TestAttempt).join(Assessment).where(
            AttemptResult.attempt_id == attempt_id,
            TestAttempt.assessment_id == assessment_id,
            Assessment.organization_id == org_id,
        )
    )
    r = result.scalar_one_or_none()
    if not r:
        raise HTTPException(404, "Result not found")
    return AttemptResultRead.model_validate(r)
