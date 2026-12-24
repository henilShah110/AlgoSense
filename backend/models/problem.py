from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    String,
    Text,
    Integer,
    DateTime,
    CheckConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

if TYPE_CHECKING:
    from models.test_case import TestCase
    from models.practice_session import PracticeSession


class Problem(Base):
    __tablename__ = "problems"

    __table_args__ = (
        CheckConstraint(
            "difficulty IN ('easy', 'medium', 'hard')",
            name="ck_problem_difficulty",
        ),
        CheckConstraint(
            "time_limit_ms > 0",
            name="ck_problem_time_limit",
        ),
        CheckConstraint(
            "memory_limit_mb > 0",
            name="ck_problem_memory_limit",
        ),
    )

    id: Mapped[str] = mapped_column(
        String(100),
        primary_key=True,
    )

    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    statement: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    difficulty: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        index=True,
    )

    tags: Mapped[list[str]] = mapped_column(
        JSONB,
        default=list,
        nullable=False,
    )

    constraints: Mapped[str] = mapped_column(
        Text,
        default="",
        nullable=False,
    )

    input_format: Mapped[str] = mapped_column(
        Text,
        default="",
        nullable=False,
    )

    output_format: Mapped[str] = mapped_column(
        Text,
        default="",
        nullable=False,
    )

    time_limit_ms: Mapped[int] = mapped_column(
        Integer,
        default=1000,
        nullable=False,
    )

    memory_limit_mb: Mapped[int] = mapped_column(
        Integer,
        default=256,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    test_cases: Mapped[list["TestCase"]] = relationship(
        back_populates="problem",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    practice_sessions: Mapped[
        list["PracticeSession"]
    ] = relationship(
        back_populates="problem",
        passive_deletes="all",
    )