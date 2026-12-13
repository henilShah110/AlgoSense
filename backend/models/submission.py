import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    String,
    Text,
    Integer,
    Float,
    DateTime,
    ForeignKey,
    Uuid,
    CheckConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

if TYPE_CHECKING:
    from models.practice_session import PracticeSession


class Submission(Base):
    __tablename__ = "submissions"

    __table_args__ = (
        CheckConstraint(
            "execution_type IN ('run', 'submit')",
            name="ck_submission_execution_type",
        ),
        CheckConstraint(
            "passed_test_cases >= 0 "
            "AND total_test_cases >= 0 "
            "AND passed_test_cases <= total_test_cases",
            name="ck_submission_test_counts",
        ),
        CheckConstraint(
            "execution_time_ms IS NULL "
            "OR execution_time_ms >= 0",
            name="ck_submission_execution_time",
        ),
        CheckConstraint(
            "memory_used_kb IS NULL "
            "OR memory_used_kb >= 0",
            name="ck_submission_memory",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4,
    )

    session_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey(
            "practice_sessions.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    source_code: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    language: Mapped[str] = mapped_column(
        String(30),
        default="cpp",
        nullable=False,
    )

    execution_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    verdict: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    execution_time_ms: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    memory_used_kb: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    passed_test_cases: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    total_test_cases: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    execution_details: Mapped[dict] = mapped_column(
        JSONB,
        default=dict,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    session: Mapped["PracticeSession"] = relationship(
        back_populates="submissions",
    )