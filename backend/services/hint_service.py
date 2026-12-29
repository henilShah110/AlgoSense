
import json
from time import perf_counter

from sqlalchemy import select

from database import SessionLocal
from models import PracticeSession
from prompts import COACH_SYSTEM_PROMPT
from repositories.hint_repository import HintRepository

from schemas import (
    ExecutionContext,
    HintRequest,
    HintResponse,
)

from services import llm

from services.execution_context import (
    format_execution_context,
)

from services.coaching_context import (
    aggregate_coaching_context,
)

from services.coaching_service import (
    generate_coaching_result,
)

from services.hint_policy import (
    get_hint_policy,
    resolve_hint_level,
)


class MissingSession(Exception):
    pass


class HintConflict(Exception):
    pass


class GenerationFailed(Exception):
    pass


def safe_context(
    context: ExecutionContext | None,
):

    if context is None:
        return None

    fields = {
        "source",
        "status",
        "status_id",
        "time",
        "memory",
        "total_tests",
        "passed_tests",
        "executed_tests",
        "failed_test_hidden",
    }

    if (
        context.source == "run"
        and not context.failed_test_hidden
    ):
        fields.update({
            "stdin",
            "stdout",
            "stderr",
            "compile_output",
            "message",
        })

    return ExecutionContext.model_validate(
        context.model_dump(include=fields)
    )


def session_problem(
    db,
    request,
    user,
    lock=False,
):

    stmt = select(PracticeSession).where(
        PracticeSession.id == request.session_id,
        PracticeSession.user_identifier == user,
    )

    session = db.scalar(
        stmt.with_for_update() if lock else stmt
    )

    if session is None:
        raise MissingSession

    if session.status != "active":
        raise HintConflict(
            "Practice session is no longer active"
        )

    if (
        request.problem_id is not None
        and str(request.problem_id)
        != session.problem_id
    ):
        raise HintConflict(
            "Problem does not match this session"
        )

    return session.problem.statement


def generate_hint(
    request: HintRequest,
    user: str,
) -> HintResponse:

    statement = request.problem_statement
    snapshot = request.code

    context = safe_context(
        request.execution_context
    )

    previous_hints = []
    previous_levels = []

    if (
        not request.structured
        and request.hint_level > 3
    ):
        raise HintConflict(
            "Levels 4 and 5 require structured coaching"
        )

    if request.session_id is not None:

        with SessionLocal() as db:

            statement = session_problem(
                db,
                request,
                user,
            )

            if request.structured:

                history = aggregate_coaching_context(
                    db=db,
                    session_id=request.session_id,
                    user_identifier=user,
                )

                previous_hints = history.previous_hints
                previous_levels = history.previous_levels

    effective_level = request.hint_level

    if request.structured:

        effective_level = resolve_hint_level(
            requested_level=request.hint_level,
            previous_levels=previous_levels,
        )

    coaching = None
    fallback = None
    retrieval = None

    start = perf_counter()

    try:

        if request.structured:

            result = generate_coaching_result(
                problem_statement=statement,
                code=snapshot,
                question=request.question,
                hint_level=effective_level,
                execution_context=context,
                previous_hints=previous_hints,
                use_retrieval=True,
            )

            coaching = result.response
            fallback = result.guardrail_fallback
            retrieval = result.retrieval
            hint = coaching.hint

        else:

            data = {
                "problem_statement": statement,
                "source_code": snapshot,
                "user_question": request.question,
                "execution_evidence":
                    format_execution_context(context),
            }

            guidance = {
                1: "Give one small conceptual nudge.",
                2: "Identify a useful observation or data structure.",
                3: "Outline the next algorithmic steps without giving complete code.",
            }

            prompt = (
                "Analyze the following user-provided "
                "data and provide a coaching hint "
                "according to your system instructions. "
                + guidance[effective_level]
                + "\n\n"
                + json.dumps(
                    data,
                    ensure_ascii=False,
                    indent=2,
                )
            )

            hint = llm.generate_response(
                prompt=prompt,
                system_instruction=COACH_SYSTEM_PROMPT,
            )

        if not hint or not hint.strip():
            raise ValueError("Empty response")

    except Exception as exc:
        raise GenerationFailed from exc

    latency = round(
        (perf_counter() - start) * 1000
    )

    response_data = {
        "hint": hint,
    }

    if request.structured:

        response_data.update({
            "coaching": coaching,
            "requested_hint_level": request.hint_level,
            "effective_hint_level": effective_level,
            "guardrail_fallback": fallback,
            "retrieval": retrieval,
        })

    if request.session_id is None:

        return HintResponse(**response_data)

    with SessionLocal.begin() as db:

        session_problem(
            db,
            request,
            user,
            lock=True,
        )

        row = HintRepository(db).create(
            session_id=request.session_id,
            code_snapshot=snapshot,
            hint_content=hint,
            hint_level=effective_level,
            execution_context=(
                context.model_dump(
                    mode="json",
                    exclude_none=True,
                )
                if context
                else None
            ),
            model_name=llm.MODEL,
            latency_ms=latency,
            coaching_metadata=(
                coaching.model_dump(mode="json")
                if coaching is not None
                else None
            ),
            requested_hint_level=(
                request.hint_level
                if request.structured
                else None
            ),
            guardrail_fallback=fallback,
            retrieval_metadata=(
                retrieval.model_dump(mode="json")
                if retrieval is not None
                else None
            ),
        )

        db.flush()

        response_data["hint_id"] = row.id

        result = HintResponse(**response_data)

    return result
