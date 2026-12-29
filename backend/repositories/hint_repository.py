import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from models import Hint, PracticeSession


class HintRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        session_id: uuid.UUID,
        code_snapshot: str,
        hint_content: str,
        hint_level: int,
        execution_context: dict | None = None,
        model_name: str | None = None,
        latency_ms: int | None = None,
        coaching_metadata: dict | None = None,
        requested_hint_level: int | None = None,
        guardrail_fallback: bool | None = None,
        retrieval_metadata: dict | None = None,
    ) -> Hint:

        hint = Hint(
            session_id=session_id,
            code_snapshot=code_snapshot,
            hint_content=hint_content,
            hint_level=hint_level,
            execution_context=execution_context,
            model_name=model_name,
            latency_ms=latency_ms,
            coaching_metadata=coaching_metadata,
            requested_hint_level=requested_hint_level,
            guardrail_fallback=guardrail_fallback,
            retrieval_metadata=retrieval_metadata,
        )

        self.db.add(hint)

        return hint

    def get_by_id(
        self,
        hint_id: uuid.UUID,
        user_identifier: str,
    ) -> Hint | None:

        stmt = (
            select(Hint)
            .join(PracticeSession)
            .where(
                Hint.id == hint_id,
                PracticeSession.user_identifier
                == user_identifier,
            )
        )

        return self.db.scalar(stmt)

    def get_history(
        self,
        user_identifier: str,
        session_id: uuid.UUID | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Hint]:

        stmt = (
            select(Hint)
            .join(PracticeSession)
            .where(
                PracticeSession.user_identifier
                == user_identifier
            )
        )

        if session_id is not None:
            stmt = stmt.where(
                Hint.session_id == session_id
            )

        stmt = (
            stmt
            .order_by(
                Hint.created_at.desc(),
                Hint.id.desc(),
            )
            .offset(offset)
            .limit(limit)
        )

        return list(
            self.db.scalars(stmt).all()
        )

    def count_for_session(
        self,
        session_id: uuid.UUID,
        user_identifier: str,
    ) -> int:

        stmt = (
            select(func.count(Hint.id))
            .select_from(Hint)
            .join(PracticeSession)
            .where(
                Hint.session_id == session_id,
                PracticeSession.user_identifier
                == user_identifier,
            )
        )

        return self.db.scalar(stmt) or 0

    def get_highest_hint_level(
        self,
        session_id: uuid.UUID,
        user_identifier: str,
    ) -> int:

        stmt = (
            select(func.max(Hint.hint_level))
            .select_from(Hint)
            .join(PracticeSession)
            .where(
                Hint.session_id == session_id,
                PracticeSession.user_identifier
                == user_identifier,
                Hint.hint_level.between(1, 5),
                Hint.guardrail_fallback.is_not(True),
            )
        )

        return self.db.scalar(stmt) or 0