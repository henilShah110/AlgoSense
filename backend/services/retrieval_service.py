
import logging

from dataclasses import dataclass
from time import perf_counter

from sqlalchemy import select
from sqlalchemy.orm import Session

from database import SessionLocal
from models.knowledge_chunk import KnowledgeChunk

from rag_schemas import (
    RetrievedSource,
    RetrievalMetadata,
)

from schemas import ExecutionContext

from services.embeddings import (
    EMBEDDING_MODEL,
    embed_query,
    normalize_embedding,
)

from services.hint_policy import get_hint_policy


logger = logging.getLogger(__name__)

DEFAULT_TOP_K = 3
DEFAULT_MIN_SIMILARITY = 0.55


@dataclass(frozen=True)
class RetrievedChunk:

    source: RetrievedSource
    content: str


def search_knowledge_by_vector(
    db: Session,
    query_vector: list[float],
    hint_level: int,
    top_k: int = DEFAULT_TOP_K,
    min_similarity: float = DEFAULT_MIN_SIMILARITY,
) -> list[RetrievedChunk]:

    get_hint_policy(hint_level)

    if not 1 <= top_k <= 20:
        raise ValueError("Invalid top_k")

    if not 0.0 <= min_similarity <= 1.0:
        raise ValueError("Invalid similarity threshold")

    vector = normalize_embedding(
        query_vector
    )

    distance = KnowledgeChunk.embedding.cosine_distance(
        vector
    )

    statement = (
        select(
            KnowledgeChunk.id,
            KnowledgeChunk.source,
            KnowledgeChunk.topic,
            KnowledgeChunk.title,
            KnowledgeChunk.content,
            KnowledgeChunk.min_hint_level,
            distance.label("distance"),
        )
        .where(
            KnowledgeChunk.min_hint_level <= hint_level,
            KnowledgeChunk.embedding_model == EMBEDDING_MODEL,
            distance <= 1.0 - min_similarity,
        )
        .order_by(
            distance.asc(),
            KnowledgeChunk.id.asc(),
        )
        .limit(top_k)
    )

    rows = db.execute(statement).all()

    return [
        RetrievedChunk(
            source=RetrievedSource(
                chunk_id=row.id,
                source=row.source,
                topic=row.topic,
                title=row.title,
                min_hint_level=row.min_hint_level,
                similarity=max(
                    -1.0,
                    min(
                        1.0,
                        1.0 - float(row.distance),
                    ),
                ),
            ),
            content=row.content,
        )
        for row in rows
    ]


def retrieve_knowledge(
    query: str,
    hint_level: int,
    top_k: int = DEFAULT_TOP_K,
    min_similarity: float = DEFAULT_MIN_SIMILARITY,
) -> list[RetrievedChunk]:

    get_hint_policy(hint_level)

    # Generate the query vector before opening
    # the database session.

    query_vector = embed_query(query)

    with SessionLocal() as db:

        return search_knowledge_by_vector(
            db=db,
            query_vector=query_vector,
            hint_level=hint_level,
            top_k=top_k,
            min_similarity=min_similarity,
        )


def build_retrieval_query(
    problem_statement: str,
    question: str,
    execution_context: ExecutionContext | None = None,
) -> str:

    parts = [
        "Programming problem:",
        problem_statement[:1200],
        "Student question:",
        question[:500],
    ]

    if execution_context is not None:

        parts.append(
            "Reported execution status: "
            + execution_context.status[:100]
        )

    return "\n".join(parts)


def retrieve_for_coaching(
    problem_statement: str,
    question: str,
    hint_level: int,
    execution_context: ExecutionContext | None = None,
) -> tuple[list[RetrievedChunk], RetrievalMetadata]:

    start = perf_counter()

    query = build_retrieval_query(
        problem_statement=problem_statement,
        question=question,
        execution_context=execution_context,
    )

    try:

        chunks = retrieve_knowledge(
            query=query,
            hint_level=hint_level,
        )

        status = (
            "retrieved"
            if chunks
            else "no_match"
        )

    except Exception as exc:

        logger.warning(
            "Knowledge retrieval unavailable: %s",
            type(exc).__name__,
        )

        chunks = []
        status = "unavailable"

    metadata = RetrievalMetadata(
        status=status,
        embedding_model=EMBEDDING_MODEL,
        latency_ms=round(
            (perf_counter() - start) * 1000
        ),
        sources=[
            chunk.source
            for chunk in chunks
        ],
    )

    return chunks, metadata
