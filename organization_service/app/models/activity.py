"""Activity model — Practice, Assessment, Interview, Contest."""

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Enum, ForeignKey, String, func
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.enums.activity import ActivityStatus, ActivityType
from app.models.base import Base


class Activity(Base):
    """
    Activity — org-hosted workflows.
    - PRACTICE: user selects track, solves questions, streaks/ratings
    - ASSESSMENT: recruiter creates test, invites candidates, proctored attempt
    - INTERVIEW: live room, shared editor, rubric evaluation
    - CONTEST: timed competition, leaderboard, rankings
    """

    __tablename__ = "activities"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    organization_id: Mapped[str] = mapped_column(
        CHAR(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    type: Mapped[ActivityType] = mapped_column(
        Enum(ActivityType),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    status: Mapped[ActivityStatus] = mapped_column(
        Enum(ActivityStatus),
        nullable=False,
        default=ActivityStatus.ACTIVE,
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

    organization: Mapped["Organization"] = relationship(
        "Organization",
        back_populates="activities",
    )
