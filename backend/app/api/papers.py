import uuid
from fastapi import APIRouter, Depends, HTTPException, Query

from app.schemas.paper import PaperResponse, PaperListResponse, PaperDetailResponse
from app.utils.dependencies import get_paper_service
from app.services.paper_service import PaperService
from app.utils.auth import get_current_user, HTTPAuthorizationCredentials, security
from app.models.user import User
from app.ml.embedding_engine import EmbeddingEngine

router = APIRouter(prefix="/api/papers", tags=["Papers"])


@router.get("", response_model=PaperListResponse)
async def list_papers(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    sort_by: str = Query("date", regex="^(date|citations)$"),
    paper_service: PaperService = Depends(get_paper_service),
):
    papers, total = paper_service.list_all(page=page, size=size, sort_by=sort_by)
    return PaperListResponse(
        total=total,
        page=page,
        size=size,
        results=[PaperResponse.model_validate(p) for p in papers],
    )


@router.get("/{paper_id}", response_model=PaperDetailResponse)
async def get_paper(
    paper_id: uuid.UUID,
    paper_service: PaperService = Depends(get_paper_service),
):
    paper = paper_service.get_by_id(paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    return PaperDetailResponse.model_validate(paper)


@router.get("/{paper_id}/similar", response_model=list[PaperResponse])
async def get_similar_papers(
    paper_id: uuid.UUID,
    top_k: int = Query(10, ge=1, le=50),
    paper_service: PaperService = Depends(get_paper_service),
):
    paper = paper_service.get_by_id(paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    engine = EmbeddingEngine()
    from app.ml.content_based import ContentBasedRecommender
    cb = ContentBasedRecommender(engine)
    similar = cb.recommend_by_paper(str(paper_id), top_k=top_k)

    results = []
    for pid, score in similar:
        p = paper_service.get_by_id(uuid.UUID(pid))
        if p:
            results.append(PaperResponse.model_validate(p))
    return results


@router.get("/trending", response_model=list[PaperResponse])
async def get_trending(
    limit: int = Query(20, ge=1, le=100),
    paper_service: PaperService = Depends(get_paper_service),
):
    papers = paper_service.get_trending(limit=limit)
    return [PaperResponse.model_validate(p) for p in papers]
