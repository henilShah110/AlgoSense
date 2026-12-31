import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    String,
    Text,
    Integer,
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


class Hint(Base):
    __tablename__ = "hints"

    __table_args__ = (
        CheckConstraint(
            "hint_level >= 1",
            name="ck_hint_level",
        ),
        CheckConstraint(
            "latency_ms IS NULL OR latency_ms >= 0",
            name="ck_hint_latency",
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

    code_snapshot: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    hint_content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    hint_level: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
    )

    execution_context: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    coaching_metadata: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    retrieval_metadata: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    requested_hint_level: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    guardrail_fallback: Mapped[bool | None] = mapped_column(
        nullable=True,
    )

    model_name: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    latency_ms: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    session: Mapped["PracticeSession"] = relationship(
        back_populates="hints",
    )