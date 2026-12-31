
import math

from google.genai import types

from services.llm import client


EMBEDDING_MODEL = "gemini-embedding-001"

EMBEDDING_DIMENSION = 768


def normalize_embedding(
    values: list[float],
) -> list[float]:

    if len(values) != EMBEDDING_DIMENSION:
        raise ValueError(
            f"Expected {EMBEDDING_DIMENSION} dimensions, "
            f"received {len(values)}"
        )

    vector = [float(value) for value in values]

    if not all(math.isfinite(value) for value in vector):
        raise ValueError(
            "Embedding contains non-finite values"
        )

    norm = math.sqrt(
        sum(value * value for value in vector)
    )

    if norm == 0 or not math.isfinite(norm):
        raise ValueError("Invalid embedding norm")

    return [
        value / norm
        for value in vector
    ]


def _generate_embeddings(
    texts: list[str],
    task_type: str,
) -> list[list[float]]:

    if not texts:
        return []

    cleaned_texts = [
        text.strip()
        for text in texts
    ]

    if any(not text for text in cleaned_texts):
        raise ValueError(
            "Embedding input cannot be empty"
        )

    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=cleaned_texts,
        config=types.EmbedContentConfig(
            task_type=task_type,
            output_dimensionality=EMBEDDING_DIMENSION,
        ),
    )

    embeddings = response.embeddings or []

    if len(embeddings) != len(cleaned_texts):
        raise RuntimeError(
            "Embedding provider returned an "
            "unexpected number of vectors"
        )

    return [
        normalize_embedding(
            list(embedding.values or [])
        )
        for embedding in embeddings
    ]


def embed_documents(
    texts: list[str],
) -> list[list[float]]:

    return _generate_embeddings(
        texts=texts,
        task_type="RETRIEVAL_DOCUMENT",
    )


def embed_query(
    query: str,
) -> list[float]:

    return _generate_embeddings(
        texts=[query],
        task_type="RETRIEVAL_QUERY",
    )[0]


def cosine_similarity(
    first: list[float],
    second: list[float],
) -> float:

    a = normalize_embedding(first)
    b = normalize_embedding(second)

    similarity = sum(
        x * y
        for x, y in zip(a, b)
    )

    return max(-1.0, min(1.0, similarity))
