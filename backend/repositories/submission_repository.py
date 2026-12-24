import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from models import Submission, PracticeSession


class SubmissionRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        session_id: uuid.UUID,
        source_code: str,
        language: str,
        execution_type: str,
        verdict: str,
        execution_time_ms: float | None,
        memory_used_kb: int | None,
        passed_test_cases: int,
        total_test_cases: int,
        execution_details: dict,
    ) -> Submission:

        submission = Submission(
            session_id=session_id,
            source_code=source_code,
            language=language,
            execution_type=execution_type,
            verdict=verdict,
            execution_time_ms=execution_time_ms,
            memory_used_kb=memory_used_kb,
            passed_test_cases=passed_test_cases,
            total_test_cases=total_test_cases,
            execution_details=execution_details,
        )

        self.db.add(submission)

        return submission

    def get_by_id(
        self,
        submission_id: uuid.UUID,
        user_identifier: str,
    ) -> Submission | None:

        stmt = (
            select(Submission)
            .join(PracticeSession)
            .where(
                Submission.id == submission_id,
                PracticeSession.user_identifier
                == user_identifier,
            )
        )

        return self.db.scalar(stmt)

    def get_history(
        self,
        user_identifier: str,
        session_id: uuid.UUID | None = None,
        execution_type: str | None = None,
        verdict: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Submission]:

        stmt = (
            select(Submission)
            .join(PracticeSession)
            .where(
                PracticeSession.user_identifier
                == user_identifier
            )
        )

        if session_id is not None:
            stmt = stmt.where(
                Submission.session_id == session_id
            )

        if execution_type is not None:
            stmt = stmt.where(
                Submission.execution_type
                == execution_type
            )

        if verdict is not None:
            stmt = stmt.where(
                Submission.verdict == verdict
            )

        stmt = (
            stmt
            .order_by(
                Submission.created_at.desc(),
                Submission.id.desc(),
            )
            .offset(offset)
            .limit(limit)
        )

        return list(
            self.db.scalars(stmt).all()
        )