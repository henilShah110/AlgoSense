import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    String,
    Text,
    DateTime,
    ForeignKey,
    Uuid,
    CheckConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

from sqlalchemy import Index, text

if TYPE_CHECKING:
    from models.problem import Problem
    from models.submission import Submission
    from models.hint import Hint


class PracticeSession(Base):
    __tablename__ = "practice_sessions"

    __table_args__ = (
        CheckConstraint(
            "status IN ('active', 'completed', 'abandoned')",
            name="ck_practice_session_status",
        ),
        Index(
            "uq_active_session_user_problem",
            "user_identifier",
            "problem_id",
            unique=True,
            postgresql_where=text("status = 'active'"),
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4,
    )

    problem_id: Mapped[str] = mapped_column(
        String(100),
        ForeignKey(
            "problems.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    user_identifier: Mapped[str] = mapped_column(
        String(100),
        default="local-user",
        nullable=False,
        index=True,
    )

    current_code: Mapped[str] = mapped_column(
        Text,
        default="",
        nullable=False,
    )

    language: Mapped[str] = mapped_column(
        String(30),
        default="cpp",
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="active",
        nullable=False,
    )

    started_at: Mapped[datetime] = mapped_column(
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

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    problem: Mapped["Problem"] = relationship(
        back_populates="practice_sessions",
    )

    submissions: Mapped[list["Submission"]] = relationship(
        back_populates="session",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    hints: Mapped[list["Hint"]] = relationship(
        back_populates="session",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )