import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from database import get_db
from repositories.hint_repository import HintRepository
from schemas import HintDetailResponse, HintRequest, HintResponse, HintSummaryResponse
from services.hint_service import (
    GenerationFailed, HintConflict, MissingSession, generate_hint,
)

router = APIRouter(tags=["Hints"])
USER = "local-user"


@router.post("/hint", response_model=HintResponse, response_model_exclude_none=True)
def get_hint(request: HintRequest):
    try:
        return generate_hint(request, USER)
    except MissingSession as exc:
        raise HTTPException(404, "Practice session not found") from exc
    except HintConflict as exc:
        raise HTTPException(409, str(exc)) from exc
    except GenerationFailed as exc:
        raise HTTPException(502, "Failed to generate AI hint") from exc
    except SQLAlchemyError as exc:
        raise HTTPException(503, "Hint database operation failed") from exc


@router.get("/hints", response_model=list[HintSummaryResponse])
def list_hints(session_id: uuid.UUID | None = None,
               limit: int = Query(50, ge=1, le=100),
               offset: int = Query(0, ge=0),
               db: Session = Depends(get_db)):
    return HintRepository(db).get_history(USER, session_id, limit, offset)


@router.get("/hints/{hint_id}", response_model=HintDetailResponse)
def hint_detail(hint_id: uuid.UUID, db: Session = Depends(get_db)):
    hint = HintRepository(db).get_by_id(hint_id, USER)
    if hint is None:
        raise HTTPException(404, "Hint not found")
    return hint
