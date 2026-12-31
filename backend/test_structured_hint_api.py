
import uuid
from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy import delete

from database import SessionLocal
from main import app
from models import Hint, PracticeSession, Problem

from coaching_schemas import CoachingResponse

from services.coaching_service import CoachingResult

from services.coaching_guardrails import (
    create_safe_fallback,
)

from rag_schemas import RetrievalMetadata, RetrievedSource


client = TestClient(app)


def test_structured_hints():

    pid = "coaching-test-" + uuid.uuid4().hex
    sid = uuid.uuid4()

    with SessionLocal.begin() as db:

        db.add(
            Problem(
                id=pid,
                title="Coaching test",
                statement="Database problem statement",
                difficulty="easy",
                tags=[],
            )
        )

        db.flush()

        db.add(
            PracticeSession(
                id=sid,
                problem_id=pid,
                current_code="Code A",
                user_identifier="local-user",
                language="cpp",
                status="active",
            )
        )

    body = {
        "session_id": str(sid),
        "problem_id": pid,
        "problem_statement": "Client statement",
        "code": "Code A",
        "question": "How can I improve?",
        "hint_level": 5,
        "structured": True,
    }

    coaching = CoachingResponse(
        mistake_type="complexity",
        diagnosis="Repeated computation detected.",
        hint="Think about avoiding repeated work.",
        guiding_question="What can you reuse?",
        confidence=0.8,
        estimated_time_complexity="O(n^2)",
        estimated_space_complexity="O(1)",
    )

    metadata = RetrievalMetadata(
        status="retrieved",
        embedding_model="gemini-embedding-001",
        latency_ms=15,
        sources=[
            RetrievedSource(
                chunk_id="test-chunk",
                source="test.md",
                topic="arrays",
                title="Repeated computation",
                min_hint_level=1,
                similarity=0.8,
            )
        ],
    )

    successful_result = CoachingResult(
        response=coaching,
        guardrail_fallback=False,
        retrieval=metadata,
    )

    try:

        with patch(
            "services.hint_service.generate_coaching_result"
        ) as mock:

            mock.return_value = successful_result

            response = client.post(
                "/hint",
                json=body,
            )

            assert response.status_code == 200, response.text

            data = response.json()

            assert data["retrieval"]["status"] == "retrieved"
            assert len(data["retrieval"]["sources"]) == 1

            assert mock.call_args.kwargs["use_retrieval"] is True

            assert data["requested_hint_level"] == 5
            assert data["effective_hint_level"] == 1
            assert data["guardrail_fallback"] is False
            assert data["coaching"]["mistake_type"] == "complexity"

            hid = uuid.UUID(data["hint_id"])

            assert mock.call_args.kwargs["hint_level"] == 1

            assert (
                mock.call_args.kwargs["problem_statement"]
                == "Database problem statement"
            )

            print("PASS: Structured API and progression")

            with SessionLocal() as db:

                row = db.get(Hint, hid)

                assert row.hint_level == 1
                assert row.requested_hint_level == 5
                assert row.guardrail_fallback is False
                assert row.code_snapshot == "Code A"
                assert row.retrieval_metadata["status"] == "retrieved"

                assert (
                    row.coaching_metadata["mistake_type"]
                    == "complexity"
                )

            print("PASS: Structured metadata persistence")

            mock.return_value = CoachingResult(
                response=create_safe_fallback(),
                guardrail_fallback=True,
            )

            response = client.post(
                "/hint",
                json=body,
            )

            assert response.status_code == 200
            assert response.json()["effective_hint_level"] == 2
            assert response.json()["guardrail_fallback"] is True

            mock.return_value = successful_result

            response = client.post(
                "/hint",
                json=body,
            )

            assert response.status_code == 200
            assert response.json()["effective_hint_level"] == 2

            assert (
                coaching.hint
                in mock.call_args.kwargs["previous_hints"]
            )

            print("PASS: Fallback does not unlock progression")
            print("PASS: Historical context integration")

            response = client.post(
                "/hint",
                json=body,
            )

            assert response.status_code == 200
            assert response.json()["effective_hint_level"] == 3

            print("PASS: Successful hints unlock next level")

            mock.reset_mock()

            invalid = body | {
                "session_id": str(uuid.uuid4())
            }

            assert client.post(
                "/hint",
                json=invalid,
            ).status_code == 404

            mock.assert_not_called()

            print("PASS: Session validation before inference")

        detail = client.get(
            f"/hints/{hid}"
        ).json()

        assert detail["coaching_metadata"]["mistake_type"] == "complexity"
        assert detail["retrieval_metadata"]["status"] == "retrieved"

        assert "execution_context" not in detail

        print("PASS: Structured history retrieval")

    finally:

        with SessionLocal.begin() as db:

            db.execute(
                delete(Hint).where(
                    Hint.session_id == sid
                )
            )

            db.execute(
                delete(PracticeSession).where(
                    PracticeSession.id == sid
                )
            )

            db.execute(
                delete(Problem).where(
                    Problem.id == pid
                )
            )


if __name__ == "__main__":

    test_structured_hints()

    print("\nALL STRUCTURED HINT API TESTS PASSED")
