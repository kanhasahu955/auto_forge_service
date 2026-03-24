"""Question model — Coding, MCQ, SQL."""

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Enum, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.mysql import JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.enums.question import QuestionType
from app.models.base import Base


class Question(Base):
    """Question — Coding, MCQ, or SQL. Linked to assessment."""

    __tablename__ = "questions"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    assessment_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("assessments.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    type: Mapped[QuestionType] = mapped_column(
        Enum(QuestionType),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)  # Problem statement / question text
    options: Mapped[dict | None] = mapped_column(JSON, nullable=True)  # MCQ options: {"a": "...", "b": "..."}
    correct_answer: Mapped[str | None] = mapped_column(Text, nullable=True)  # For MCQ/SQL; for Coding: expected output
    metadata_: Mapped[dict | None] = mapped_column("metadata", JSON, nullable=True)  # Constraints, test cases
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    max_score: Mapped[int] = mapped_column(Integer, default=10, nullable=False)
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
        back_populates="questions",
    )
    submissions: Mapped[list["QuestionSubmission"]] = relationship(
        "QuestionSubmission",
        back_populates="question",
    )
