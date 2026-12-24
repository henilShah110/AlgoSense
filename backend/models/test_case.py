import uuid
from typing import TYPE_CHECKING

from sqlalchemy import (
    String,
    Text,
    Boolean,
    Integer,
    ForeignKey,
    Uuid,
    UniqueConstraint,
    CheckConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base

if TYPE_CHECKING:
    from models.problem import Problem


class TestCase(Base):
    __tablename__ = "test_cases"

    __table_args__ = (
        UniqueConstraint(
            "problem_id",
            "position",
            name="uq_test_case_position",
        ),
        CheckConstraint(
            "position >= 0",
            name="ck_test_case_position",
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
            ondelete="CASCADE",
        ),
        nullable=False,
    )

    input_data: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    expected_output: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    is_sample: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    position: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    problem: Mapped["Problem"] = relationship(
        back_populates="test_cases",
    )