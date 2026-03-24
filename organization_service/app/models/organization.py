"""Organization model — tenant/org.

Schema aligned with auth_service for shared DB: id CHAR(36) UUID, name, slug.
(type/status can be added via migration when auth schema is extended)
"""

from datetime import datetime
from uuid import uuid4

from sqlalchemy import DateTime, String, func
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Organization(Base):
    """Organization — Individual, Institute, College, or Company."""

    __tablename__ = "organizations"

    id: Mapped[str] = mapped_column(
        CHAR(36),
        primary_key=True,
        default=lambda: str(uuid4()),
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(128), unique=True, nullable=False, index=True)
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
    # type/status: add via migration when auth extends schema

    activities: Mapped[list["Activity"]] = relationship(
        "Activity",
        back_populates="organization",
        lazy="selectin",
    )
    members: Mapped[list["OrganizationMember"]] = relationship(
        "OrganizationMember",
        back_populates="organization",
    )
    member_invitations: Mapped[list["MemberInvitation"]] = relationship(
        "MemberInvitation",
        back_populates="organization",
    )
    assessments: Mapped[list["Assessment"]] = relationship(
        "Assessment",
        back_populates="organization",
    )
