# Retrieve relevant historical hints within a bounded context budget.

from dataclasses import dataclass
from uuid import UUID

from sqlalchemy.orm import Session

from repositories.hint_repository import HintRepository


MAX_HISTORY_HINTS = 5
MAX_HINT_LENGTH = 1000
MAX_HISTORY_LENGTH = 4000


@dataclass
class CoachingContext:

    previous_hints: list[str]
    previous_levels: list[int]


def aggregate_coaching_context(
    db: Session,
    session_id: UUID,
    user_identifier: str,
) -> CoachingContext:

    repository = HintRepository(db)

    history = repository.get_history(
        user_identifier=user_identifier,
        session_id=session_id,
        limit=MAX_HISTORY_HINTS,
    )

    highest_level = repository.get_highest_hint_level(
        session_id=session_id,
        user_identifier=user_identifier,
    )

    previous_levels = (
        [highest_level]
        if highest_level > 0
        else []
    )

    previous_hints = []
    remaining_budget = MAX_HISTORY_LENGTH

    for row in history:

        if remaining_budget <= 0:
            break

        content = row.hint_content.strip()

        if not content:
            continue

        allowed_length = min(
            MAX_HINT_LENGTH,
            remaining_budget,
        )

        content = content[:allowed_length]

        previous_hints.append(content)
        remaining_budget -= len(content)

    previous_hints.reverse()

    return CoachingContext(
        previous_hints=previous_hints,
        previous_levels=previous_levels,
    )