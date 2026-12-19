import uuid

from fastapi.testclient import TestClient
from sqlalchemy import delete

from main import app
from database import SessionLocal

from models import Problem, PracticeSession

from services.submission_service import (
    SubmissionService,
    TestExecutionResult,
)


client = TestClient(app)


def test_submission_persistence():

    problem_id = f"test-{uuid.uuid4().hex}"

    with SessionLocal() as db:

        db.add(
            Problem(
                id=problem_id,
                title="Submission Integration Test",
                statement="Temporary test problem",
                difficulty="easy",
                tags=["testing"],
            )
        )

        db.commit()

    try:

        response = client.post(
            "/sessions",
            json={
                "problem_id": problem_id,
                "initial_code": "latest editor code",
            },
        )

        assert response.status_code == 201

        session_id = uuid.UUID(
            response.json()["session"]["id"]
        )

        # Test 1: Accepted Run.
        with SessionLocal() as db:

            service = SubmissionService(db)

            submission = service.record_execution(
                session_id=session_id,
                user_identifier="local-user",
                problem_id=problem_id,
                source_code="run code",
                language="cpp",
                execution_type="run",
                verdict="Accepted",
                test_results=[
                    TestExecutionResult(
                        position=0,
                        verdict="Accepted",
                        time_seconds="0.003",
                        memory_kb=2048,
                    )
                ],
                total_test_cases=1,
            )

            assert submission.execution_time_ms == 3.0
            assert submission.memory_used_kb == 2048

            assert submission.session.status == "active"

            assert (
                submission.session.current_code
                == "latest editor code"
            )

        print("PASS: Accepted Run persistence")
        print("PASS: Runtime and memory normalization")
        print("PASS: Run does not complete session")
        print("PASS: Latest editor code preserved")

        # Test 2: Wrong Answer submission.
        with SessionLocal() as db:

            service = SubmissionService(db)

            submission = service.record_execution(
                session_id=session_id,
                user_identifier="local-user",
                problem_id=problem_id,
                source_code="incorrect code",
                language="cpp",
                execution_type="submit",
                verdict="Wrong Answer",
                test_results=[
                    TestExecutionResult(
                        position=0,
                        verdict="Accepted",
                        time_seconds="0.002",
                        memory_kb=1024,
                    ),
                    TestExecutionResult(
                        position=1,
                        verdict="Wrong Answer",
                        time_seconds="0.005",
                        memory_kb=2048,
                    ),
                ],
                total_test_cases=2,
            )

            assert submission.passed_test_cases == 1
            assert submission.total_test_cases == 2
            assert submission.execution_time_ms == 5.0
            assert submission.session.status == "active"

        print("PASS: Wrong Answer persistence")

        # Test 3: Accepted submission.
        with SessionLocal() as db:

            service = SubmissionService(db)

            submission = service.record_execution(
                session_id=session_id,
                user_identifier="local-user",
                problem_id=problem_id,
                source_code="correct code",
                language="cpp",
                execution_type="submit",
                verdict="Accepted",
                test_results=[
                    TestExecutionResult(
                        position=0,
                        verdict="Accepted",
                        time_seconds="0.002",
                        memory_kb=1024,
                    ),
                    TestExecutionResult(
                        position=1,
                        verdict="Accepted",
                        time_seconds="0.004",
                        memory_kb=1536,
                    ),
                ],
                total_test_cases=2,
            )

            accepted_id = submission.id

            assert submission.session.status == "completed"

            assert (
                submission.session.completed_at
                is not None
            )

        print("PASS: Accepted submission persistence")
        print("PASS: Automatic session completion")

        # Test 4: Submission history.
        response = client.get(
            "/submissions",
            params={
                "session_id": str(session_id),
            },
        )

        assert response.status_code == 200

        history = response.json()

        assert len(history) == 3

        assert all(
            "source_code" not in item
            and "execution_details" not in item
            for item in history
        )

        print("PASS: Submission history")

        # Test 5: Retrieve historical source code.
        response = client.get(
            f"/submissions/{accepted_id}"
        )

        assert response.status_code == 200

        data = response.json()

        assert data["source_code"] == "correct code"
        assert "execution_details" not in data

        print("PASS: Historical source code retrieval")
        print("PASS: Internal execution details protected")

        # Test 6: Filter submissions.
        response = client.get(
            "/submissions",
            params={
                "session_id": str(session_id),
                "execution_type": "submit",
            },
        )

        assert response.status_code == 200
        assert len(response.json()) == 2

        print("PASS: Submission filtering")

        # Test 7: Verify completed session.
        response = client.get(
            f"/sessions/{session_id}"
        )

        assert response.status_code == 200
        assert response.json()["status"] == "completed"

        print("PASS: Session completion persisted")

        # Test 8: Missing submission.
        response = client.get(
            f"/submissions/{uuid.uuid4()}"
        )

        assert response.status_code == 404

        print("PASS: Missing submission handling")

        print("\nAll submission persistence tests passed!")

    finally:

        with SessionLocal() as db:

            db.execute(
                delete(PracticeSession).where(
                    PracticeSession.problem_id
                    == problem_id
                )
            )

            db.execute(
                delete(Problem).where(
                    Problem.id == problem_id
                )
            )

            db.commit()

        print("Temporary test data cleaned up.")


if __name__ == "__main__":
    test_submission_persistence()