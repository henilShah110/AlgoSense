
import math
import sys

from types import SimpleNamespace
from unittest.mock import patch

from services.embeddings import (
    EMBEDDING_MODEL,
    EMBEDDING_DIMENSION,
    normalize_embedding,
    cosine_similarity,
    embed_documents,
    embed_query,
)


def test_normalization():

    vector = [2.0] * EMBEDDING_DIMENSION

    normalized = normalize_embedding(vector)

    assert len(normalized) == EMBEDDING_DIMENSION

    norm = math.sqrt(
        sum(value * value for value in normalized)
    )

    assert math.isclose(norm, 1.0, abs_tol=1e-6)

    invalid_vectors = [
        [],
        [1.0, 2.0, 3.0],
        [0.0] * EMBEDDING_DIMENSION,
        [float("nan")] * EMBEDDING_DIMENSION,
    ]

    for invalid in invalid_vectors:

        try:
            normalize_embedding(invalid)

        except ValueError:
            pass

        else:
            raise AssertionError(
                "Invalid vector was accepted"
            )

    print("PASS: Embedding normalization and validation")


def test_similarity():

    first = [0.0] * EMBEDDING_DIMENSION
    second = [0.0] * EMBEDDING_DIMENSION

    first[0] = 1.0
    second[1] = 1.0

    assert math.isclose(
        cosine_similarity(first, first),
        1.0,
        abs_tol=1e-6,
    )

    assert math.isclose(
        cosine_similarity(first, second),
        0.0,
        abs_tol=1e-6,
    )

    print("PASS: Cosine similarity")


def test_embedding_service():

    fake_embedding = SimpleNamespace(
        values=[1.0] * EMBEDDING_DIMENSION,
    )

    with patch("services.embeddings.client") as mock:

        mock.models.embed_content.return_value = (
            SimpleNamespace(
                embeddings=[
                    fake_embedding,
                    fake_embedding,
                ],
            )
        )

        documents = embed_documents([
            "Binary search",
            "Hash maps",
        ])

        assert len(documents) == 2

        assert len(documents[0]) == EMBEDDING_DIMENSION

        config = (
            mock.models.embed_content
            .call_args.kwargs["config"]
        )

        assert config.task_type == "RETRIEVAL_DOCUMENT"

        mock.models.embed_content.return_value = (
            SimpleNamespace(
                embeddings=[fake_embedding],
            )
        )

        query = embed_query(
            "How can I search a sorted array?"
        )

        assert len(query) == EMBEDDING_DIMENSION

        config = (
            mock.models.embed_content
            .call_args.kwargs["config"]
        )

        assert config.task_type == "RETRIEVAL_QUERY"

    print("PASS: Document and query embedding service")


def test_live_retrieval():

    documents = [
        (
            "Hash maps",
            "Hash maps store keys and allow "
            "efficient average constant-time lookup. "
            "They help avoid repeated linear searches."
        ),
        (
            "Binary search",
            "Binary search efficiently finds values "
            "in sorted arrays by repeatedly halving "
            "the search interval."
        ),
        (
            "Graph traversal",
            "Breadth-first search explores graph "
            "vertices level by level using a queue."
        ),
    ]

    question = (
        "How can I efficiently locate an element "
        "in a sorted array?"
    )

    vectors = embed_documents([
        content
        for _, content in documents
    ])

    query_vector = embed_query(question)

    rankings = sorted(
        [
            (
                documents[i][0],
                cosine_similarity(
                    query_vector,
                    vector,
                ),
            )
            for i, vector in enumerate(vectors)
        ],
        key=lambda result: result[1],
        reverse=True,
    )

    print(f"\nEmbedding model: {EMBEDDING_MODEL}")
    print(f"Vector dimensions: {len(query_vector)}")
    print(f"\nQuery: {question}\n")

    for rank, (title, score) in enumerate(
        rankings,
        start=1,
    ):

        print(
            f"{rank}. {title}: {score:.4f}"
        )

    assert rankings[0][0] == "Binary search", rankings

    print("\nPASS: Live semantic retrieval smoke test")


if __name__ == "__main__":

    test_normalization()
    test_similarity()
    test_embedding_service()

    print("\nALL OFFLINE EMBEDDING TESTS PASSED")

    if "--live" in sys.argv:
        test_live_retrieval()
