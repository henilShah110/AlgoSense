
from unittest.mock import patch

from coaching_schemas import CoachingResponse

from rag_schemas import (
    RetrievedSource,
    RetrievalMetadata,
)

from services.embeddings import EMBEDDING_MODEL

from services.coaching_service import (
    build_coaching_prompt,
    generate_coaching_result,
)

from services.retrieval_service import (
    RetrievedChunk,
)


def make_chunk(level, title, content):

    return RetrievedChunk(
        source=RetrievedSource(
            chunk_id=f"test-{level}",
            source="test.md",
            topic="arrays",
            title=title,
            min_hint_level=level,
            similarity=0.8,
        ),
        content=content,
    )


def test_rag_prompt():

    low = make_chunk(
        1,
        "Conceptual guidance",
        "Avoid repeated computation.",
    )

    high = make_chunk(
        5,
        "Detailed walkthrough",
        "RESTRICTED_KNOWLEDGE",
    )

    prompt = build_coaching_prompt(
        problem_statement="Two Sum",
        code="Student code",
        question="How can I improve?",
        hint_level=1,
        retrieved_knowledge=[low, high],
    )

    assert "Avoid repeated computation." in prompt

    assert "RESTRICTED_KNOWLEDGE" not in prompt

    print("PASS: RAG context and secondary level filtering")


def test_rag_generation():

    chunk = make_chunk(
        1,
        "Repeated work",
        "Inspect repeated computation.",
    )

    metadata = RetrievalMetadata(
        status="retrieved",
        embedding_model=EMBEDDING_MODEL,
        latency_ms=15,
        sources=[chunk.source],
    )

    coaching = CoachingResponse(
        mistake_type="complexity",
        diagnosis="Repeated computation detected.",
        hint="Consider avoiding repeated work.",
        guiding_question="What information is reusable?",
        confidence=0.8,
        estimated_time_complexity="O(n^2)",
        estimated_space_complexity="O(1)",
    )

    with patch(
        "services.coaching_service.retrieve_for_coaching",
        return_value=([chunk], metadata),
    ) as retrieval:

        with patch(
            "services.coaching_service.llm."
            "generate_structured_response",
            return_value=coaching,
        ) as generate:

            result = generate_coaching_result(
                problem_statement="Two Sum",
                code="Student code",
                question="How can I improve?",
                hint_level=1,
                use_retrieval=True,
            )

            retrieval.assert_called_once()

            generate.assert_called_once()

            assert (
                "Inspect repeated computation."
                in generate.call_args.kwargs["prompt"]
            )

            assert result.retrieval == metadata
            assert result.guardrail_fallback is False

    print("PASS: RAG coaching generation and source metadata")


def test_rag_unavailable():

    metadata = RetrievalMetadata(
        status="unavailable",
        embedding_model=EMBEDDING_MODEL,
        latency_ms=50,
        sources=[],
    )

    response = CoachingResponse(
        mistake_type="unknown",
        diagnosis="Further investigation needed.",
        hint="Trace your current implementation.",
        guiding_question="What result do you expect?",
        confidence=0.5,
    )

    with patch(
        "services.coaching_service.retrieve_for_coaching",
        return_value=([], metadata),
    ):

        with patch(
            "services.coaching_service.llm."
            "generate_structured_response",
            return_value=response,
        ):

            result = generate_coaching_result(
                problem_statement="Example problem",
                code="Student code",
                question="Help me",
                hint_level=1,
                use_retrieval=True,
            )

            assert result.response == response
            assert result.retrieval.status == "unavailable"

    print("PASS: Coaching continues without RAG")


if __name__ == "__main__":

    test_rag_prompt()
    test_rag_generation()
    test_rag_unavailable()

    print("\nALL RAG COACHING TESTS PASSED")
