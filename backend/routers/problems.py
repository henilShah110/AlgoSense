from typing import Literal

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)
from sqlalchemy.orm import Session

from database import get_db
from repositories.problem_repository import (
    ProblemRepository,
)
from schemas import (
    ProblemSummaryResponse,
    ProblemDetailResponse,
    SampleTestCaseResponse,
)


router = APIRouter(
    prefix="/problems",
    tags=["Problems"],
)


@router.get(
    "",
    response_model=list[ProblemSummaryResponse],
)
def list_problems(

    difficulty: Literal[
        "easy",
        "medium",
        "hard",
    ] | None = None,

    tag: str | None = Query(
        default=None,
        max_length=100,
    ),

    limit: int = Query(
        default=50,
        ge=1,
        le=100,
    ),

    offset: int = Query(
        default=0,
        ge=0,
    ),

    db: Session = Depends(get_db),
):

    repository = ProblemRepository(db)

    return repository.get_all(
        difficulty=difficulty,
        tag=tag,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/{problem_id}",
    response_model=ProblemDetailResponse,
)
def get_problem(

    problem_id: str,

    db: Session = Depends(get_db),
):

    repository = ProblemRepository(db)

    problem = repository.get_by_id(
        problem_id
    )

    if problem is None:
        raise HTTPException(
            status_code=404,
            detail="Problem not found",
        )

    sample_cases = (
        repository.get_sample_test_cases(
            problem_id
        )
    )

    return ProblemDetailResponse(
        id=problem.id,
        title=problem.title,
        difficulty=problem.difficulty,
        tags=problem.tags,
        statement=problem.statement,
        constraints=problem.constraints,
        input_format=problem.input_format,
        output_format=problem.output_format,
        time_limit_ms=problem.time_limit_ms,
        memory_limit_mb=problem.memory_limit_mb,
        examples=[
            SampleTestCaseResponse.model_validate(
                test_case
            )
            for test_case in sample_cases
        ],
    )