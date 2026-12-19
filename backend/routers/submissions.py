import uuid

from typing import Literal

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)
from sqlalchemy.orm import Session

from database import get_db

from repositories.submission_repository import (
    SubmissionRepository,
)

from schemas import (
    SubmissionSummaryResponse,
    SubmissionDetailResponse,
)


router = APIRouter(
    prefix="/submissions",
    tags=["Submissions"],
)

LOCAL_USER = "local-user"


@router.get(
    "",
    response_model=list[
        SubmissionSummaryResponse
    ],
)
def list_submissions(

    session_id: uuid.UUID | None = None,

    execution_type: Literal[
        "run",
        "submit",
    ] | None = None,

    verdict: str | None = Query(
        default=None,
        max_length=50,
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

    repository = SubmissionRepository(db)

    return repository.get_history(
        user_identifier=LOCAL_USER,
        session_id=session_id,
        execution_type=execution_type,
        verdict=verdict,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/{submission_id}",
    response_model=SubmissionDetailResponse,
)
def get_submission(
    submission_id: uuid.UUID,
    db: Session = Depends(get_db),
):

    repository = SubmissionRepository(db)

    submission = repository.get_by_id(
        submission_id=submission_id,
        user_identifier=LOCAL_USER,
    )

    if submission is None:
        raise HTTPException(
            status_code=404,
            detail="Submission not found",
        )

    return submission