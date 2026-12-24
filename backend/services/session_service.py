import uuid

from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from models import PracticeSession
from repositories.problem_repository import (
    ProblemRepository,
)
from repositories.session_repository import (
    SessionRepository,
)


class ProblemNotFoundError(Exception):
    pass


class SessionNotFoundError(Exception):
    pass


class SessionInactiveError(Exception):
    pass


class SessionService:

    def __init__(self, db: Session):

        self.db = db

        self.sessions = SessionRepository(db)
        self.problems = ProblemRepository(db)

    def start_or_resume(
        self,
        problem_id: str,
        user_identifier: str,
        initial_code: str = "",
        language: str = "cpp",
    ) -> tuple[PracticeSession, bool]:

        problem = self.problems.get_by_id(
            problem_id
        )

        if problem is None:
            raise ProblemNotFoundError(
                "Problem not found"
            )

        existing = self.sessions.get_active_session(
            problem_id=problem_id,
            user_identifier=user_identifier,
        )

        if existing is not None:
            return existing, False

        session = self.sessions.create(
            problem_id=problem_id,
            user_identifier=user_identifier,
            initial_code=initial_code,
            language=language,
        )

        try:

            self.db.commit()
            self.db.refresh(session)

            return session, True

        except IntegrityError as exc:

            self.db.rollback()

            constraint_name = getattr(
                getattr(exc.orig, "diag", None),
                "constraint_name",
                None,
            )

            if (
                constraint_name
                != "uq_active_session_user_problem"
            ):
                raise

            existing = (
                self.sessions.get_active_session(
                    problem_id=problem_id,
                    user_identifier=user_identifier,
                )
            )

            if existing is not None:
                return existing, False

            raise

    def get_session(
        self,
        session_id: uuid.UUID,
        user_identifier: str,
    ) -> PracticeSession:

        session = self.sessions.get_by_id(
            session_id,
            user_identifier,
        )

        if session is None:
            raise SessionNotFoundError(
                "Practice session not found"
            )

        return session

    def save_code(
        self,
        session_id: uuid.UUID,
        user_identifier: str,
        code: str,
    ) -> PracticeSession:

        session = self.sessions.get_by_id(
            session_id,
            user_identifier,
            for_update=True,
        )

        if session is None:
            raise SessionNotFoundError(
                "Practice session not found"
            )

        if session.status != "active":
            raise SessionInactiveError(
                "Cannot modify an inactive session"
            )

        session.current_code = code
        session.updated_at = func.now()

        self.db.commit()
        self.db.refresh(session)

        return session

    def abandon_session(
        self,
        session_id: uuid.UUID,
        user_identifier: str,
    ) -> PracticeSession:

        session = self.sessions.get_by_id(
            session_id,
            user_identifier,
            for_update=True,
        )

        if session is None:
            raise SessionNotFoundError(
                "Practice session not found"
            )

        if session.status == "abandoned":
            return session

        if session.status != "active":
            raise SessionInactiveError(
                "Cannot abandon a completed session"
            )

        session.status = "abandoned"
        session.updated_at = func.now()

        self.db.commit()
        self.db.refresh(session)

        return session