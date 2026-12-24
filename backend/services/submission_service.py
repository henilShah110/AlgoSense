import math
import uuid

from dataclasses import dataclass
from typing import Literal

from sqlalchemy import func
from sqlalchemy.orm import Session

from models import Submission

from repositories.session_repository import (
    SessionRepository,
)

from repositories.submission_repository import (
    SubmissionRepository,
)

from services.session_service import (
    SessionNotFoundError,
    SessionInactiveError,
)


class SessionMismatchError(Exception):
    pass


@dataclass(frozen=True)
class TestExecutionResult:

    position: int
    verdict: str

    time_seconds: float | str | None = None
    memory_kb: int | None = None


def normalize_time(
    value: float | str | None,
) -> float | None:

    if value is None:
        return None

    try:
        seconds = float(value)

        if not math.isfinite(seconds):
            return None

        if seconds < 0:
            return None

        return seconds * 1000

    except (ValueError, TypeError):
        return None


class SubmissionService:

    def __init__(self, db: Session):

        self.db = db

        self.sessions = SessionRepository(db)

        self.submissions = SubmissionRepository(db)

    def validate_session(
        self,
        session_id: uuid.UUID,
        user_identifier: str,
        problem_id: str,
        language: str,
    ) -> None:

        session = self.sessions.get_by_id(
            session_id,
            user_identifier,
        )

        if session is None:
            raise SessionNotFoundError(
                "Practice session not found"
            )

        if session.status != "active":
            raise SessionInactiveError(
                "Practice session is not active"
            )

        if session.problem_id != problem_id:
            raise SessionMismatchError(
                "Session belongs to another problem"
            )

        if session.language != language:
            raise SessionMismatchError(
                "Session language does not match"
            )

    def record_execution(
        self,
        session_id: uuid.UUID,
        user_identifier: str,
        problem_id: str,
        source_code: str,
        language: str,
        execution_type: Literal["run", "submit"],
        verdict: str,
        test_results: list[TestExecutionResult],
        total_test_cases: int,
    ) -> Submission:

        session = self.sessions.get_by_id(
            session_id,
            user_identifier,
            for_update=True,
        )

        if session is None:
            raise SessionNotFoundError(
                "Practice session not found"
            )

        if session.problem_id != problem_id:
            raise SessionMismatchError(
                "Session belongs to another problem"
            )

        if session.language != language:
            raise SessionMismatchError(
                "Session language does not match"
            )

        if total_test_cases < 1:
            raise ValueError(
                "Execution requires at least one test case"
            )

        positions = {
            result.position
            for result in test_results
        }

        if len(positions) != len(test_results):
            raise ValueError(
                "Duplicate test case results"
            )

        if len(test_results) > total_test_cases:
            raise ValueError(
                "Invalid test case count"
            )

        passed = sum(
            result.verdict == "Accepted"
            for result in test_results
        )

        if verdict == "Accepted" and (
            passed != total_test_cases
        ):
            raise ValueError(
                "Accepted verdict requires all tests to pass"
            )

        runtimes = [
            normalize_time(result.time_seconds)
            for result in test_results
        ]

        valid_runtimes = [
            runtime
            for runtime in runtimes
            if runtime is not None
        ]

        valid_memory = [
            result.memory_kb
            for result in test_results
            if result.memory_kb is not None
            and result.memory_kb >= 0
        ]

        execution_time_ms = max(
            valid_runtimes,
            default=None,
        )

        memory_used_kb = max(
            valid_memory,
            default=None,
        )

        execution_details = {
            "executed_test_cases": len(test_results),
            "runtime_aggregation": "max",
            "memory_aggregation": "max",
            "test_results": [
                {
                    "position": result.position,
                    "verdict": result.verdict,
                    "execution_time_ms": normalize_time(
                        result.time_seconds
                    ),
                    "memory_used_kb": (
                        result.memory_kb
                        if result.memory_kb is not None
                        and result.memory_kb >= 0
                        else None
                    ),
                }
                for result in test_results
            ],
        }

        submission = self.submissions.create(
            session_id=session_id,
            source_code=source_code,
            language=language,
            execution_type=execution_type,
            verdict=verdict,
            execution_time_ms=execution_time_ms,
            memory_used_kb=memory_used_kb,
            passed_test_cases=passed,
            total_test_cases=total_test_cases,
            execution_details=execution_details,
        )

        if session.status == "active":

            session.updated_at = func.now()

            if (
                execution_type == "submit"
                and verdict == "Accepted"
                and passed == total_test_cases
            ):
                session.status = "completed"
                session.completed_at = func.now()

        try:
            self.db.commit()
            self.db.refresh(submission)

            return submission

        except Exception:
            self.db.rollback()
            raise