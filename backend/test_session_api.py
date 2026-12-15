import uuid

from fastapi.testclient import TestClient
from sqlalchemy import delete

from main import app
from database import SessionLocal
from models import Problem, PracticeSession


client = TestClient(app)


def test_session_lifecycle():

    problem_id = f"test-{uuid.uuid4().hex}"

    # Create temporary test problem.
    with SessionLocal() as db:

        db.add(
            Problem(
                id=problem_id,
                title="Session Integration Test",
                statement="Temporary test problem",
                difficulty="easy",
                tags=["testing"],
            )
        )

        db.commit()

    try:

        # 1. Create session.
        response = client.post(
            "/sessions",
            json={
                "problem_id": problem_id,
                "initial_code": "initial code",
                "language": "cpp",
            },
        )

        assert response.status_code == 201

        data = response.json()

        assert data["created"] is True

        session_id = data["session"]["id"]

        print("PASS: Session creation")

        # 2. Save code.
        response = client.patch(
            f"/sessions/{session_id}/code",
            json={
                "code": "updated code",
            },
        )

        assert response.status_code == 200

        assert (
            response.json()["current_code"]
            == "updated code"
        )

        print("PASS: Code saving")

        # 3. Retrieve session.
        response = client.get(
            f"/sessions/{session_id}"
        )

        assert response.status_code == 200

        assert (
            response.json()["current_code"]
            == "updated code"
        )

        print("PASS: Session retrieval")

        # 4. Resume existing session.
        response = client.post(
            "/sessions",
            json={
                "problem_id": problem_id,
                "initial_code": "overwrite attempt",
            },
        )

        assert response.status_code == 200

        data = response.json()

        assert data["created"] is False

        assert (
            data["session"]["id"]
            == session_id
        )

        assert (
            data["session"]["current_code"]
            == "updated code"
        )

        print("PASS: Session resumption")

        # 5. Abandon session.
        response = client.post(
            f"/sessions/{session_id}/abandon"
        )

        assert response.status_code == 200

        assert (
            response.json()["status"]
            == "abandoned"
        )

        print("PASS: Session abandonment")

        # 6. Reject updates to inactive sessions.
        response = client.patch(
            f"/sessions/{session_id}/code",
            json={
                "code": "invalid update",
            },
        )

        assert response.status_code == 409

        print("PASS: Inactive session protection")

        # 7. Create a new attempt.
        response = client.post(
            "/sessions",
            json={
                "problem_id": problem_id,
                "initial_code": "new attempt",
            },
        )

        assert response.status_code == 201

        data = response.json()

        assert data["created"] is True

        assert (
            data["session"]["id"]
            != session_id
        )

        print("PASS: New practice attempt")

        # 8. Retrieve history.
        response = client.get(
            "/sessions",
            params={
                "problem_id": problem_id,
            },
        )

        assert response.status_code == 200

        history = response.json()

        assert len(history) == 2

        assert {
            session["status"]
            for session in history
        } == {"active", "abandoned"}

        assert all(
            "current_code" not in session
            for session in history
        )

        print("PASS: Session history")

        # 9. Invalid session ID.
        response = client.get(
            "/sessions/invalid-uuid"
        )

        assert response.status_code == 422

        print("PASS: UUID validation")

        # 10. Missing session.
        response = client.get(
            f"/sessions/{uuid.uuid4()}"
        )

        assert response.status_code == 404

        print("PASS: Missing session handling")

        # 11. Missing problem.
        response = client.post(
            "/sessions",
            json={
                "problem_id": uuid.uuid4().hex,
            },
        )

        assert response.status_code == 404

        print("PASS: Missing problem handling")

        print("\nAll session API tests passed!")

    finally:

        # Remove only this test's temporary data.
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
    test_session_lifecycle()