import json
from time import perf_counter

from sqlalchemy import select

from database import SessionLocal
from models import PracticeSession
from prompts import COACH_SYSTEM_PROMPT
from repositories.hint_repository import HintRepository
from schemas import ExecutionContext, HintRequest, HintResponse
from services import llm
from services.execution_context import format_execution_context


class MissingSession(Exception):
    pass


class HintConflict(Exception):
    pass


class GenerationFailed(Exception):
    pass


def safe_context(context: ExecutionContext | None):
    if context is None:
        return None
    fields = {"source", "status", "status_id", "time", "memory", "total_tests",
              "passed_tests", "executed_tests", "failed_test_hidden"}
    # Only custom runs may supply raw I/O. Never trust a submit's hidden flag.
    if context.source == "run" and not context.failed_test_hidden:
        fields.update({"stdin", "stdout", "stderr", "compile_output", "message"})
    return ExecutionContext.model_validate(context.model_dump(include=fields))


def session_problem(db, request, user, lock=False):
    stmt = select(PracticeSession).where(
        PracticeSession.id == request.session_id,
        PracticeSession.user_identifier == user,
    )
    session = db.scalar(stmt.with_for_update() if lock else stmt)
    if session is None:
        raise MissingSession
    if session.status != "active":
        raise HintConflict("Practice session is no longer active")
    if request.problem_id is not None and str(request.problem_id) != session.problem_id:
        raise HintConflict("Problem does not match this session")
    return session.problem.statement


def generate_hint(request: HintRequest, user: str) -> HintResponse:
    statement = request.problem_statement
    snapshot = request.code
    context = safe_context(request.execution_context)
    if request.session_id is not None:
        with SessionLocal() as db:
            statement = session_problem(db, request, user)

    data = {
        "problem_statement": statement,
        "source_code": snapshot,
        "user_question": request.question,
        "execution_evidence": format_execution_context(context),
    }
    guidance = {
        1: "Give one small conceptual nudge.",
        2: "Identify a useful observation or data structure.",
        3: "Outline the next algorithmic steps without giving complete code.",
    }
    prompt = ("Analyze the following user-provided data and provide a coaching "
              "hint according to your system instructions. "
              + guidance[request.hint_level] + "\n\n"
              + json.dumps(data, ensure_ascii=False, indent=2))

    start = perf_counter()
    try:
        hint = llm.generate_response(prompt=prompt, system_instruction=COACH_SYSTEM_PROMPT)
        if not hint or not hint.strip():
            raise ValueError("Empty response")
    except Exception as exc:
        raise GenerationFailed from exc
    latency = round((perf_counter() - start) * 1000)

    if request.session_id is None:
        return HintResponse(hint=hint)

    # Lock only for the short write. Never update the editor from a stale request.
    with SessionLocal.begin() as db:
        session_problem(db, request, user, lock=True)
        row = HintRepository(db).create(
            session_id=request.session_id, code_snapshot=snapshot,
            hint_content=hint, hint_level=request.hint_level,
            execution_context=context.model_dump(mode="json", exclude_none=True)
            if context else None,
            model_name=llm.MODEL, latency_ms=latency,
        )
        db.flush()
        result = HintResponse(hint=hint, hint_id=row.id)
    return result
