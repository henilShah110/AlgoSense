"""add vector knowledge chunks

Revision ID: 3477a01dd134
Revises: ae5b2858602b
Create Date: 2026-12-28 06:04:52.015577

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import VECTOR

# revision identifiers, used by Alembic.
revision: str = '3477a01dd134'
down_revision: Union[str, Sequence[str], None] = 'ae5b2858602b'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None



def upgrade() -> None:

    op.execute(
        "CREATE EXTENSION IF NOT EXISTS vector"
    )

    op.create_table(
        "knowledge_chunks",

        sa.Column(
            "id",
            sa.String(64),
            primary_key=True,
        ),

        sa.Column(
            "source",
            sa.String(255),
            nullable=False,
        ),

        sa.Column(
            "topic",
            sa.String(80),
            nullable=False,
        ),

        sa.Column(
            "title",
            sa.String(200),
            nullable=False,
        ),

        sa.Column(
            "content",
            sa.Text(),
            nullable=False,
        ),

        sa.Column(
            "min_hint_level",
            sa.Integer(),
            nullable=False,
        ),

        sa.Column(
            "content_hash",
            sa.String(64),
            nullable=False,
        ),

        sa.Column(
            "embedding_model",
            sa.String(100),
            nullable=False,
        ),

        sa.Column(
            "embedding",
            VECTOR(768),
            nullable=False,
        ),

        sa.CheckConstraint(
            "min_hint_level BETWEEN 1 AND 5",
            name="ck_knowledge_chunk_hint_level",
        ),
    )

    op.create_index(
        "ix_knowledge_chunks_source",
        "knowledge_chunks",
        ["source"],
    )

    op.create_index(
        "ix_knowledge_chunks_topic",
        "knowledge_chunks",
        ["topic"],
    )


def downgrade() -> None:

    op.drop_index(
        "ix_knowledge_chunks_topic",
        table_name="knowledge_chunks",
    )

    op.drop_index(
        "ix_knowledge_chunks_source",
        table_name="knowledge_chunks",
    )

    op.drop_table("knowledge_chunks")
