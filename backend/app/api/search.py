import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from app.schemas.paper import PaperResponse, PaperSearchResponse
from app.utils.dependencies import get_search_service, get_paper_service
from app.services.search_service import SearchService
from app.services.paper_service import PaperService

router = APIRouter(prefix="/api/search", tags=["Search"])


@router.get("", response_model=PaperSearchResponse)
async def search(
    query: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    mode: str = Query("hybrid", regex="^(semantic|keyword|hybrid)$"),
    categories: Optional[str] = Query(None),
    authors: Optional[str] = Query(None),
    date_from: Optional[str] = Query(None),
    date_to: Optional[str] = Query(None),
    search_service: SearchService = Depends(get_search_service),
):
    cat_list = categories.split(",") if categories else None
    auth_list = authors.split(",") if authors else None

    if mode == "semantic":
        papers, total, elapsed = search_service.semantic_search(
            query, page=page, size=size,
            categories=cat_list, authors=auth_list,
            date_from=date_from, date_to=date_to,
        )
    elif mode == "keyword":
        papers, total = search_service.paper_service.search(
            query, page=page, size=size,
            categories=cat_list, authors=auth_list,
        )
        elapsed = 0.0
    else:
        papers, total, elapsed = search_service.hybrid_search(
            query, page=page, size=size,
            categories=cat_list, authors=auth_list,
            date_from=date_from, date_to=date_to,
        )

    return PaperSearchResponse(
        total=total,
        page=page,
        size=size,
        query=query,
        results=[PaperResponse.model_validate(p) for p in papers],
        search_time_ms=elapsed,
    )


@router.get("/by-author", response_model=PaperSearchResponse)
async def search_by_author(
    author: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    search_service: SearchService = Depends(get_search_service),
):
    papers, total = search_service.search_by_author(author, page=page, size=size)
    return PaperSearchResponse(
        total=total,
        page=page,
        size=size,
        query=f"author:{author}",
        results=[PaperResponse.model_validate(p) for p in papers],
        search_time_ms=0.0,
    )


@router.get("/by-category", response_model=PaperSearchResponse)
async def search_by_category(
    category: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    search_service: SearchService = Depends(get_search_service),
):
    papers, total = search_service.search_by_category(category, page=page, size=size)
    return PaperSearchResponse(
        total=total,
        page=page,
        size=size,
        query=f"category:{category}",
        results=[PaperResponse.model_validate(p) for p in papers],
        search_time_ms=0.0,
    )
