from fastapi import FastAPI, HTTPException
from time import perf_counter
from fastapi.middleware.cors import CORSMiddleware

from services.llm import generate_response
from prompts import COACH_SYSTEM_PROMPT

import httpx
from services.executor import execute_code
from schemas import (
    HintRequest,
    HintResponse,
    RunRequest,
    RunResponse
)

import asyncio

from schemas import SubmitRequest, EvaluationResult

from services.evaluator import (
    evaluate_submission,
    sanitize_evaluation
)

from services.execution_context import (
    format_execution_context
)
import json

from fastapi import Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from database import get_db

from routers.problems import (
    router as problems_router,
)
from routers.sessions import (
    router as sessions_router,
)
from routers.submissions import (
    router as submissions_router,
)

from fastapi.concurrency import run_in_threadpool

from database import SessionLocal

from repositories.problem_repository import (
    ProblemRepository,
)

from services.submission_service import (
    SubmissionService,
    TestExecutionResult,
    SessionMismatchError,
)

from services.session_service import (
    SessionNotFoundError,
    SessionInactiveError,
)

from schemas import Problem, TestCase

app = FastAPI(
    title="AlgoSense API",
    description="AI-Powered Adaptive Competitive Programming Coach",
    version="0.2.0"
)

app.include_router(problems_router)
app.include_router(sessions_router)
app.include_router(submissions_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Content-Type"],
)


@app.get("/")
def root():
    return {
        "message": "Welcome to AlgoSense",
        "status": "running",
        "version": "0.2.0"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/hint", response_model=HintResponse)
def get_hint(request: HintRequest):

    execution_context = format_execution_context(
        request.execution_context
    )

    prompt_data = {
        "problem_statement": request.problem_statement,
        "source_code": request.code,
        "user_question": request.question,
        "execution_evidence": execution_context,
    }

    prompt = (
        "Analyze the following user-provided data and "
        "provide a coaching hint according to your "
        "system instructions.\n\n"
        + json.dumps(
            prompt_data,
            ensure_ascii=False,
            indent=2
        )
    )

    start_time = perf_counter()

    try:
        hint = generate_response(
            prompt=prompt,
            system_instruction=COACH_SYSTEM_PROMPT
        )

        return HintResponse(hint=hint)

    except Exception as exc:
        print(f"LLM Error: {type(exc).__name__}")

        raise HTTPException(
            status_code=502,
            detail="Failed to generate AI hint"
        ) from exc

    finally:
        elapsed = perf_counter() - start_time
        print(f"LLM request took {elapsed:.2f} seconds")


LOCAL_USER_IDENTIFIER = "local-user"


def validate_execution_session(
    session_id,
    problem_id,
) -> None:

    try:
        with SessionLocal() as db:

            service = SubmissionService(db)

            service.validate_session(
                session_id=session_id,
                user_identifier=LOCAL_USER_IDENTIFIER,
                problem_id=str(problem_id),
                language="cpp",
            )

    except SessionNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc

    except (
        SessionInactiveError,
        SessionMismatchError,
    ) as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc


def persist_execution(
    session_id,
    problem_id,
    source_code,
    execution_type,
    verdict,
    test_results,
    total_test_cases,
):

    try:
        with SessionLocal() as db:

            service = SubmissionService(db)

            submission = service.record_execution(
                session_id=session_id,
                user_identifier=LOCAL_USER_IDENTIFIER,
                problem_id=str(problem_id),
                source_code=source_code,
                language="cpp",
                execution_type=execution_type,
                verdict=verdict,
                test_results=test_results,
                total_test_cases=total_test_cases,
            )

            return (
                submission.id,
                submission.session.status,
            )

    except SessionNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc

    except (
        SessionInactiveError,
        SessionMismatchError,
    ) as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc

def load_problem_for_execution(
    problem_id: int,
    samples_only: bool = False,
) -> Problem:

    with SessionLocal() as db:

        repository = ProblemRepository(db)

        database_problem = repository.get_by_id(
            str(problem_id)
        )

        if database_problem is None:
            raise HTTPException(
                status_code=404,
                detail="Problem not found.",
            )

        if samples_only:
            database_test_cases = (
                repository.get_sample_test_cases(
                    str(problem_id)
                )
            )
        else:
            database_test_cases = (
                repository.get_all_test_cases(
                    str(problem_id)
                )
            )

        if not database_test_cases:
            raise HTTPException(
                status_code=409,
                detail="Problem has no available test cases.",
            )

        test_cases = [
            TestCase(
                id=case.position,
                stdin=case.input_data,
                expected_output=case.expected_output,
                is_hidden=not case.is_sample,
            )
            for case in database_test_cases
        ]

        return Problem(
            id=problem_id,
            title=database_problem.title,
            difficulty=database_problem.difficulty,
            statement=database_problem.statement,
            input_format=database_problem.input_format,
            output_format=database_problem.output_format,
            constraints=database_problem.constraints.splitlines(),
            test_cases=test_cases,
        )


@app.post("/run", response_model=RunResponse)
async def run_code(request: RunRequest):

    if not request.code.strip():
        raise HTTPException(
            status_code=422,
            detail="Source code cannot be empty.",
        )

    submission_id = None
    session_status = None

    # Validate session before execution.
    if request.session_id is not None:

        if request.problem_id is None:
            raise HTTPException(
                status_code=422,
                detail="Problem ID is required for session-associated execution.",
            )

        await run_in_threadpool(
            validate_execution_session,
            request.session_id,
            request.problem_id,
        )

    try:

        # Execute custom input using Judge0.
        result = await execute_code(
            code=request.code,
            stdin=request.stdin,
        )

        status_id = result["status"]["id"]

        if status_id == 13:
            raise HTTPException(
                status_code=502,
                detail="Execution provider encountered an internal error.",
            )

        status = result["status"]["description"]

        if status_id == 3:
            status = "Executed"

        runtime = (
            float(result["time"])
            if result.get("time") is not None
            else None
        )

        memory = result.get("memory")

        # Persist execution if associated with a session.
        if request.session_id is not None:

            test_results = [
                TestExecutionResult(
                    position=0,
                    verdict=status,
                    time_seconds=runtime,
                    memory_kb=memory,
                )
            ]

            submission_id, session_status = (
                await run_in_threadpool(
                    persist_execution,
                    session_id=request.session_id,
                    problem_id=request.problem_id,
                    source_code=request.code,
                    execution_type="run",
                    verdict=status,
                    test_results=test_results,
                    total_test_cases=1,
                )
            )

        return RunResponse(
            status_id=status_id,
            status=status,
            stdout=result.get("stdout"),
            stderr=result.get("stderr"),
            compile_output=result.get("compile_output"),
            message=result.get("message"),
            time=runtime,
            memory=memory,
            submission_id=submission_id,
            session_status=session_status,
        )

    except (TimeoutError, httpx.TimeoutException):

        raise HTTPException(
            status_code=504,
            detail="Code execution request timed out.",
        )

    except httpx.HTTPStatusError as exc:

        if exc.response.status_code == 429:
            raise HTTPException(
                status_code=503,
                detail="Execution provider rate limit reached. Try again later.",
            )

        raise HTTPException(
            status_code=502,
            detail="Execution provider returned an error.",
        )

    except httpx.RequestError:

        raise HTTPException(
            status_code=503,
            detail="Execution provider is unavailable.",
        )




@app.post("/submit", response_model=EvaluationResult)
async def submit_code(request: SubmitRequest):

    if not request.code.strip():

        raise HTTPException(
            status_code=422,
            detail="Source code cannot be empty.",
        )

    # Validate session before execution.
    if request.session_id is not None:

        await run_in_threadpool(
            validate_execution_session,
            request.session_id,
            request.problem_id,
        )

    # Retrieve problem and test cases from PostgreSQL.
    problem = await run_in_threadpool(
        load_problem_for_execution,
        request.problem_id,
        False,
    )

    try:

        # Reuse existing evaluator.
        async with asyncio.timeout(120):

            evaluation = await evaluate_submission(
                code=request.code,
                problem=problem,
            )

        # Persist session-associated submissions.
        if request.session_id is not None:

            test_results = [
                TestExecutionResult(
                    position=result.test_case_id,
                    verdict=(
                        "Accepted"
                        if result.passed
                        else result.status
                    ),
                    time_seconds=result.time,
                    memory_kb=result.memory,
                )
                for result in evaluation.results
            ]

            submission_id, session_status = (
                await run_in_threadpool(
                    persist_execution,
                    session_id=request.session_id,
                    problem_id=request.problem_id,
                    source_code=request.code,
                    execution_type="submit",
                    verdict=evaluation.verdict,
                    test_results=test_results,
                    total_test_cases=evaluation.total_tests,
                )
            )

            evaluation = evaluation.model_copy(
                update={
                    "submission_id": submission_id,
                    "session_status": session_status,
                }
            )

        # Protect hidden test case information.
        return sanitize_evaluation(evaluation)

    except (TimeoutError, httpx.TimeoutException):

        raise HTTPException(
            status_code=504,
            detail="Submission evaluation timed out.",
        )

    except httpx.HTTPStatusError as exc:

        if exc.response.status_code == 429:

            raise HTTPException(
                status_code=503,
                detail="Execution provider rate limit reached.",
            )

        raise HTTPException(
            status_code=502,
            detail="Execution provider returned an error.",
        )

    except httpx.RequestError:

        raise HTTPException(
            status_code=503,
            detail="Execution provider is unavailable.",
        )

    except RuntimeError:

        raise HTTPException(
            status_code=502,
            detail="Execution provider encountered an internal error.",
        )


@app.get("/health/db")
def database_health(
    db: Session = Depends(get_db),
):
    try:
        db.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected",
        }

    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable",
        ) from exc