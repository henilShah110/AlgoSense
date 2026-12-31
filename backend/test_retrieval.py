
import sys

from unittest.mock import patch
from uuid import uuid4

from database import SessionLocal
from models.knowledge_chunk import KnowledgeChunk

from services.embeddings import (
    EMBEDDING_MODEL,
    EMBEDDING_DIMENSION,
)

from services.retrieval_service import (
    search_knowledge_by_vector,
    retrieve_knowledge,
    retrieve_for_coaching,
)


def test_database_retrieval():

    vector = [0.0] * EMBEDDING_DIMENSION
    vector[0] = 1.0

    unrelated = [0.0] * EMBEDDING_DIMENSION
    unrelated[1] = 1.0

    prefix = uuid4().hex

    def make_chunk(
        suffix,
        level,
        embedding,
        model=EMBEDDING_MODEL,
    ):

        return KnowledgeChunk(
            id=f"{prefix}-{suffix}",
            source="retrieval-test.md",
            topic="test",
            title=suffix,
            content="Synthetic test knowledge",
            min_hint_level=level,
            content_hash="test",
            embedding_model=model,
            embedding=embedding,
        )

    with SessionLocal() as db:

        try:

            db.add_all([
                make_chunk("low", 1, vector),
                make_chunk("high", 5, vector),
                make_chunk("unrelated", 1, unrelated),
                make_chunk(
                    "wrong-model",
                    1,
                    vector,
                    model="incompatible-model",
                ),
            ])

            db.flush()

            level_one = search_knowledge_by_vector(
                db=db,
                query_vector=vector,
                hint_level=1,
                top_k=10,
                min_similarity=0.99,
            )

            ids = {
                chunk.source.chunk_id
                for chunk in level_one
            }

            assert f"{prefix}-low" in ids
            assert f"{prefix}-high" not in ids
            assert f"{prefix}-wrong-model" not in ids
            assert f"{prefix}-unrelated" not in ids

            level_five = search_knowledge_by_vector(
                db=db,
                query_vector=vector,
                hint_level=5,
                top_k=10,
                min_similarity=0.99,
            )

            ids = {
                chunk.source.chunk_id
                for chunk in level_five
            }

            assert f"{prefix}-low" in ids
            assert f"{prefix}-high" in ids

            limited = search_knowledge_by_vector(
                db=db,
                query_vector=vector,
                hint_level=5,
                top_k=1,
                min_similarity=0.99,
            )

            assert len(limited) == 1

        finally:

            db.rollback()

    print("PASS: PostgreSQL cosine vector search")
    print("PASS: Hint-level metadata filtering")
    print("PASS: Embedding model compatibility")
    print("PASS: Similarity threshold and top-k")


def test_retrieval_fallback():

    with patch(
        "services.retrieval_service.embed_query",
        side_effect=RuntimeError(
            "Embedding provider unavailable"
        ),
    ):

        chunks, metadata = retrieve_for_coaching(
            problem_statement="Search a sorted array",
            question="How can I search efficiently?",
            hint_level=3,
        )

        assert chunks == []
        assert metadata.status == "unavailable"
        assert metadata.sources == []

    print("PASS: Retrieval graceful degradation")


def test_live_retrieval():

    question = (
        "How can I efficiently locate an "
        "element in a sorted array?"
    )

    for level in [1, 3, 5]:

        results = retrieve_knowledge(
            query=question,
            hint_level=level,
        )

        print(f"\nAssistance level {level}:")

        for chunk in results:

            source = chunk.source

            assert source.min_hint_level <= level

            print(
                f"  {source.title} | "
                f"Level {source.min_hint_level} | "
                f"Similarity: {source.similarity:.4f}"
            )

        if not results:
            print("  No relevant knowledge found")

    print("\nPASS: Live knowledge retrieval")


if __name__ == "__main__":

    test_database_retrieval()
    test_retrieval_fallback()

    print("\nALL RETRIEVAL TESTS PASSED")

    if "--live" in sys.argv:
        test_live_retrieval()
