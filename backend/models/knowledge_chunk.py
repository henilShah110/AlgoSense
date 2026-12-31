
from sqlalchemy import (
    String,
    Text,
    Integer,
    CheckConstraint,
)

from sqlalchemy.orm import Mapped, mapped_column

from pgvector.sqlalchemy import VECTOR

from database import Base


class KnowledgeChunk(Base):

    __tablename__ = "knowledge_chunks"

    __table_args__ = (
        CheckConstraint(
            "min_hint_level BETWEEN 1 AND 5",
            name="ck_knowledge_chunk_hint_level",
        ),
    )

    id: Mapped[str] = mapped_column(
        String(64),
        primary_key=True,
    )

    source: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True,
    )

    topic: Mapped[str] = mapped_column(
        String(80),
        nullable=False,
        index=True,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    min_hint_level: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    content_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
    )

    embedding_model: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    embedding: Mapped[list[float]] = mapped_column(
        VECTOR(768),
        nullable=False,
    )
