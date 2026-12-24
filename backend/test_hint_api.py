"""Run against the development database. No live Gemini requests."""
import uuid
from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy import delete

from database import SessionLocal
from main import app
from models import Hint, PracticeSession, Problem
from repositories.hint_repository import HintRepository

client = TestClient(app)


def test_hints():
    pid = "hint-test-" + uuid.uuid4().hex
    sid = uuid.uuid4()
    with SessionLocal.begin() as db:
        db.add(Problem(id=pid, title="Hint test", statement="Database statement",
                       difficulty="easy", tags=[]))
        db.flush()
        db.add(PracticeSession(id=sid, problem_id=pid, current_code="Code A",
                               user_identifier="local-user", language="cpp", status="active"))

    legacy = dict(problem_statement="Client statement", question="Why?", code="Code A")
    body = dict(legacy, session_id=str(sid), problem_id=pid, hint_level=2,
                execution_context=dict(source="submit", status="Wrong Answer",
                                       failed_test_hidden=True, total_tests=3,
                                       passed_tests=1, failed_test_input="PRIVATE_INPUT",
                                       stdout="PRIVATE_OUTPUT", stderr="PRIVATE_ERROR"))
    try:
        with patch("services.hint_service.llm.generate_response") as mock:
            mock.return_value = "Try a set."
            assert client.post("/hint", json=legacy).json() == {"hint": "Try a set."}
            mock.reset_mock()
            for change, expected in [
                (dict(session_id=str(uuid.uuid4())), 404),
                (dict(problem_id="different"), 409),
                (dict(hint_level=0), 422),
            ]:
                assert client.post("/hint", json=body | change).status_code == expected
            mock.assert_not_called()
            print("PASS legacy response and pre-generation validation")

            def edit_during_call(prompt, system_instruction):
                assert "PRIVATE_" not in prompt and "Database statement" in prompt
                assert "Code A" in prompt
                with SessionLocal.begin() as db:
                    db.get(PracticeSession, sid).current_code = "Code B"
                return "Check the complement."

            mock.side_effect = edit_during_call
            response = client.post("/hint", json=body)
            assert response.status_code == 200, response.text
            hid = response.json()["hint_id"]
            with SessionLocal() as db:
                row = db.get(Hint, uuid.UUID(hid))
                assert row.code_snapshot == "Code A" and row.hint_level == 2
                assert row.latency_ms >= 0 and row.model_name
                assert row.execution_context["passed_tests"] == 1
                assert "PRIVATE_" not in str(row.execution_context)
                assert db.get(PracticeSession, sid).current_code == "Code B"
                assert HintRepository(db).get_by_id(row.id, "other") is None
            print("PASS snapshot, editor preservation, filtering, ownership and telemetry")

            mock.side_effect = RuntimeError("provider failure")
            assert client.post("/hint", json=body).status_code == 502
            mock.side_effect = None
            mock.return_value = " "
            assert client.post("/hint", json=body).status_code == 502

            def abandon(**kwargs):
                with SessionLocal.begin() as db:
                    db.get(PracticeSession, sid).status = "abandoned"
                return "Late hint"

            mock.side_effect = abandon
            assert client.post("/hint", json=body).status_code == 409
            mock.reset_mock()
            assert client.post("/hint", json=body).status_code == 409
            mock.assert_not_called()
            print("PASS provider failure, empty result and session closure")

        history = client.get("/hints", params={"session_id": str(sid)}).json()
        assert len(history) == 1 and history[0]["id"] == hid
        assert "code_snapshot" not in history[0] and "execution_context" not in history[0]
        detail = client.get(f"/hints/{hid}").json()
        assert detail["code_snapshot"] == "Code A" and "execution_context" not in detail
        assert client.get(f"/hints/{uuid.uuid4()}").status_code == 404
        print("PASS history and detail. All hint API checks passed.")
    finally:
        with SessionLocal.begin() as db:
            db.execute(delete(Hint).where(Hint.session_id == sid))
            db.execute(delete(PracticeSession).where(PracticeSession.id == sid))
            db.execute(delete(Problem).where(Problem.id == pid))


if __name__ == "__main__":
    test_hints()
