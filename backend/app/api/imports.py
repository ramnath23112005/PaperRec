from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks

from app.schemas.paper import PaperResponse, PaperListResponse
from app.utils.dependencies import get_paper_service, get_arxiv_service
from app.services.paper_service import PaperService
from app.services.arxiv_service import ArxivImportService
from app.utils.auth import get_current_user
from app.models.user import User
from app.ml.embedding_engine import EmbeddingEngine

router = APIRouter(prefix="/api/import", tags=["Import"])


@router.post("/arxiv/recent", response_model=PaperListResponse)
async def import_recent_arxiv(
    category: str = Query("cs.*"),
    max_results: int = Query(100, ge=1, le=500),
    background_tasks: BackgroundTasks = None,
    current_user: User = Depends(get_current_user),
    paper_service: PaperService = Depends(get_paper_service),
    arxiv_service: ArxivImportService = Depends(get_arxiv_service),
):
    import asyncio
    papers_data = await arxiv_service.fetch_recent(
        category=category, max_results=max_results
    )
    created = paper_service.bulk_create(papers_data)

    if background_tasks:
        background_tasks.add_task(_generate_embeddings_for_papers, created)

    return PaperListResponse(
        total=len(created),
        page=1,
        size=len(created),
        results=[PaperResponse.model_validate(p) for p in created],
    )


@router.post("/arxiv/search", response_model=PaperListResponse)
async def import_arxiv_search(
    query: str = Query(..., min_length=1),
    max_results: int = Query(100, ge=1, le=500),
    background_tasks: BackgroundTasks = None,
    current_user: User = Depends(get_current_user),
    paper_service: PaperService = Depends(get_paper_service),
    arxiv_service: ArxivImportService = Depends(get_arxiv_service),
):
    import asyncio
    papers_data = await arxiv_service.search(query=query, max_results=max_results)
    created = paper_service.bulk_create(papers_data)

    if background_tasks:
        background_tasks.add_task(_generate_embeddings_for_papers, created)

    return PaperListResponse(
        total=len(created),
        page=1,
        size=len(created),
        results=[PaperResponse.model_validate(p) for p in created],
    )


def _generate_embeddings_for_papers(papers):
    engine = EmbeddingEngine()
    texts = []
    ids = []
    for p in papers:
        text = f"{p.title} {p.abstract}"
        texts.append(text)
        ids.append(str(p.id))

    if texts:
        embeddings = engine.encode_bert(texts)
        engine.add_to_index(ids, embeddings)

        from app.database import SessionLocal
        db = SessionLocal()
        try:
            for p, emb in zip(papers, embeddings):
                p.embedding_raw = emb.tolist()
                db.add(p)
            db.commit()
        finally:
            db.close()
