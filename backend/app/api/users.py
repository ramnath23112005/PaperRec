import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from app.schemas.user import (
    UserResponse, UserUpdate,
    UserInterestCreate, UserInterestResponse,
    UserInteractionCreate, UserInteractionResponse,
    SavedPaperCreate, SavedPaperResponse,
)
from app.schemas.paper import PaperResponse
from app.utils.dependencies import get_user_service, get_paper_service
from app.services.user_service import UserService
from app.services.paper_service import PaperService
from app.utils.auth import get_current_user
from app.models.user import User

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.get("/me", response_model=UserResponse)
async def get_profile(current_user: User = Depends(get_current_user)):
    return UserResponse.model_validate(current_user)


@router.put("/me", response_model=UserResponse)
async def update_profile(
    data: UserUpdate,
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service),
):
    user = current_user
    if data.full_name is not None:
        user.full_name = data.full_name
    if data.affiliation is not None:
        user.affiliation = data.affiliation
    if data.research_interests is not None:
        user.research_interests = data.research_interests
        user_service.update_interests(current_user.id, data.research_interests)

    from app.database import SessionLocal
    db = SessionLocal()
    db.add(user)
    db.commit()
    db.refresh(user)
    db.close()

    return UserResponse.model_validate(user)


@router.post("/interactions", response_model=UserInteractionResponse)
async def log_interaction(
    data: UserInteractionCreate,
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service),
):
    interaction = user_service.add_interaction(
        user_id=current_user.id,
        paper_id=data.paper_id,
        interaction_type=data.interaction_type,
        duration_seconds=data.duration_seconds,
        rating=data.rating,
        source=data.source,
    )
    return UserInteractionResponse.model_validate(interaction)


@router.get("/interactions", response_model=list[UserInteractionResponse])
async def get_interactions(
    limit: int = Query(100, ge=1, le=500),
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service),
):
    interactions = user_service.get_interaction_history(current_user.id, limit=limit)
    return [UserInteractionResponse.model_validate(i) for i in interactions]


@router.post("/saved", response_model=SavedPaperResponse)
async def save_paper(
    data: SavedPaperCreate,
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service),
):
    saved = user_service.save_paper(
        user_id=current_user.id,
        paper_id=data.paper_id,
        note=data.note,
        tags=data.tags,
        folder=data.folder,
    )
    return SavedPaperResponse.model_validate(saved)


@router.delete("/saved/{paper_id}")
async def unsave_paper(
    paper_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service),
):
    user_service.unsave_paper(current_user.id, paper_id)
    return {"status": "ok"}


@router.get("/saved", response_model=list[dict])
async def get_saved_papers(
    folder: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service),
    paper_service: PaperService = Depends(get_paper_service),
):
    saved = user_service.get_saved_papers(current_user.id, folder=folder)
    results = []
    for s in saved:
        paper = paper_service.get_by_id(s.paper_id)
        if paper:
            results.append({
                **SavedPaperResponse.model_validate(s).model_dump(),
                "paper": PaperResponse.model_validate(paper).model_dump(),
            })
    return results
