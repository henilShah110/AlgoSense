import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from models import PracticeSession


class SessionRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(
        self,
        session_id: uuid.UUID,
        user_identifier: str,
        for_update: bool = False,
    ) -> PracticeSession | None:

        stmt = select(PracticeSession).where(
            PracticeSession.id == session_id,
            PracticeSession.user_identifier
            == user_identifier,
        )

        if for_update:
            stmt = stmt.with_for_update()

        return self.db.scalar(stmt)

    def get_active_session(
        self,
        problem_id: str,
        user_identifier: str,
    ) -> PracticeSession | None:

        stmt = select(PracticeSession).where(
            PracticeSession.problem_id == problem_id,
            PracticeSession.user_identifier
            == user_identifier,
            PracticeSession.status == "active",
        )

        return self.db.scalar(stmt)

    def create(
        self,
        problem_id: str,
        user_identifier: str,
        initial_code: str = "",
        language: str = "cpp",
    ) -> PracticeSession:

        session = PracticeSession(
            problem_id=problem_id,
            user_identifier=user_identifier,
            current_code=initial_code,
            language=language,
            status="active",
        )

        self.db.add(session)

        return session

    def get_history(
        self,
        user_identifier: str,
        problem_id: str | None = None,
        status: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[PracticeSession]:

        stmt = select(PracticeSession).where(
            PracticeSession.user_identifier
            == user_identifier
        )

        if problem_id is not None:
            stmt = stmt.where(
                PracticeSession.problem_id
                == problem_id
            )

        if status is not None:
            stmt = stmt.where(
                PracticeSession.status == status
            )

        stmt = (
            stmt
            .order_by(
                PracticeSession.updated_at.desc(),
                PracticeSession.id.desc(),
            )
            .offset(offset)
            .limit(limit)
        )

        return list(
            self.db.scalars(stmt).all()
        )