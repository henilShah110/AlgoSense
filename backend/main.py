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

from problems import get_problem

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

app = FastAPI(
    title="AlgoSense API",
    description="AI-Powered Adaptive Competitive Programming Coach",
    version="0.2.0"
)

app.include_router(problems_router)
app.include_router(sessions_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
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


@app.post("/run", response_model=RunResponse)
async def run_code(request: RunRequest):

    if not request.code.strip():
        raise HTTPException(
            status_code=422,
            detail="Source code cannot be empty."
        )

    try:

        result = await execute_code(
            code=request.code,
            stdin=request.stdin
        )

        status_id = result["status"]["id"]

        if status_id == 13:
            raise HTTPException(
                status_code=502,
                detail="Execution provider encountered an internal error."
            )

        status = result["status"]["description"]

        if status_id == 3:
            status = "Executed"

        return RunResponse(
            status_id=status_id,
            status=status,

            stdout=result.get("stdout"),
            stderr=result.get("stderr"),

            compile_output=result.get("compile_output"),
            message=result.get("message"),

            time=(
                float(result["time"])
                if result.get("time") is not None
                else None
            ),

            memory=result.get("memory")
        )

    except (TimeoutError, httpx.TimeoutException):

        raise HTTPException(
            status_code=504,
            detail="Code execution request timed out."
        )

    except httpx.HTTPStatusError as exc:

        if exc.response.status_code == 429:
            raise HTTPException(
                status_code=503,
                detail="Execution provider rate limit reached. Try again later."
            )

        raise HTTPException(
            status_code=502,
            detail="Execution provider returned an error."
        )

    except httpx.RequestError:

        raise HTTPException(
            status_code=503,
            detail="Execution provider is unavailable."
        )


@app.post("/submit", response_model=EvaluationResult)
async def submit_code(request: SubmitRequest):

    if not request.code.strip():

        raise HTTPException(
            status_code=422,
            detail="Source code cannot be empty."
        )

    problem = get_problem(request.problem_id)

    if problem is None:

        raise HTTPException(
            status_code=404,
            detail="Problem not found."
        )

    try:

        async with asyncio.timeout(120):

            evaluation = await evaluate_submission(
                code=request.code,
                problem=problem
            )

        return sanitize_evaluation(evaluation)

    except (TimeoutError, httpx.TimeoutException):

        raise HTTPException(
            status_code=504,
            detail="Submission evaluation timed out."
        )

    except httpx.HTTPStatusError as exc:

        if exc.response.status_code == 429:

            raise HTTPException(
                status_code=503,
                detail="Execution provider rate limit reached."
            )

        raise HTTPException(
            status_code=502,
            detail="Execution provider returned an error."
        )

    except httpx.RequestError:

        raise HTTPException(
            status_code=503,
            detail="Execution provider is unavailable."
        )

    except RuntimeError:

        raise HTTPException(
            status_code=502,
            detail="Execution provider encountered an internal error."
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