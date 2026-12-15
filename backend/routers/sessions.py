import uuid

from typing import Literal

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    Response,
)
from sqlalchemy.orm import Session

from database import get_db

from repositories.session_repository import (
    SessionRepository,
)

from services.session_service import (
    SessionService,
    ProblemNotFoundError,
    SessionNotFoundError,
    SessionInactiveError,
)

from schemas import (
    StartSessionRequest,
    StartSessionResponse,
    SaveSessionCodeRequest,
    PracticeSessionResponse,
    PracticeSessionSummaryResponse,
)


router = APIRouter(
    prefix="/sessions",
    tags=["Practice Sessions"],
)


LOCAL_USER = "local-user"


@router.post(
    "",
    response_model=StartSessionResponse,
)
def start_session(
    request: StartSessionRequest,
    response: Response,
    db: Session = Depends(get_db),
):

    service = SessionService(db)

    try:

        session, created = service.start_or_resume(
            problem_id=request.problem_id,
            user_identifier=LOCAL_USER,
            initial_code=request.initial_code,
            language=request.language,
        )

        response.status_code = (
            201 if created else 200
        )

        return StartSessionResponse(
            session=PracticeSessionResponse.model_validate(
                session
            ),
            created=created,
        )

    except ProblemNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc


@router.get(
    "",
    response_model=list[
        PracticeSessionSummaryResponse
    ],
)
def list_sessions(

    problem_id: str | None = None,

    status: Literal[
        "active",
        "completed",
        "abandoned",
    ] | None = None,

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

    repository = SessionRepository(db)

    return repository.get_history(
        user_identifier=LOCAL_USER,
        problem_id=problem_id,
        status=status,
        limit=limit,
        offset=offset,
    )


@router.get(
    "/{session_id}",
    response_model=PracticeSessionResponse,
)
def get_session(
    session_id: uuid.UUID,
    db: Session = Depends(get_db),
):

    service = SessionService(db)

    try:

        return service.get_session(
            session_id,
            LOCAL_USER,
        )

    except SessionNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc


@router.patch(
    "/{session_id}/code",
    response_model=PracticeSessionResponse,
)
def save_session_code(
    session_id: uuid.UUID,
    request: SaveSessionCodeRequest,
    db: Session = Depends(get_db),
):

    service = SessionService(db)

    try:

        return service.save_code(
            session_id=session_id,
            user_identifier=LOCAL_USER,
            code=request.code,
        )

    except SessionNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc

    except SessionInactiveError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc


@router.post(
    "/{session_id}/abandon",
    response_model=PracticeSessionResponse,
)
def abandon_session(
    session_id: uuid.UUID,
    db: Session = Depends(get_db),
):

    service = SessionService(db)

    try:

        return service.abandon_session(
            session_id,
            LOCAL_USER,
        )

    except SessionNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc

    except SessionInactiveError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc