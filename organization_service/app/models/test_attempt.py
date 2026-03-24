"""Test attempt — candidate attempts assessment with timer."""

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Enum, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.enums.question import AttemptStatus
from app.models.base import Base


class TestAttempt(Base):
    """Candidate's attempt at an assessment. Timer-enabled."""

    __tablename__ = "test_attempts"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    assessment_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("assessments.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    candidate_email: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    user_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)  # If candidate logged in
    candidate_invitation_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("candidate_invitations.id", ondelete="SET NULL"),
        nullable=True,
    )
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[AttemptStatus] = mapped_column(
        Enum(AttemptStatus),
        nullable=False,
        default=AttemptStatus.IN_PROGRESS,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    assessment: Mapped["Assessment"] = relationship(
        "Assessment",
        back_populates="attempts",
    )
    question_submissions: Mapped[list["QuestionSubmission"]] = relationship(
        "QuestionSubmission",
        back_populates="attempt",
    )
    result: Mapped["AttemptResult | None"] = relationship(
        "AttemptResult",
        back_populates="attempt",
        uselist=False,
    )
