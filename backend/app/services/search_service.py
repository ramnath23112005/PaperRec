import uuid
import logging
import time
from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.models.paper import Paper, PaperAuthor, PaperCategory
from app.ml import EmbeddingEngine
from app.services.paper_service import PaperService

logger = logging.getLogger(__name__)


class SearchService:
    def __init__(self, db: Session):
        self.db = db
        self.paper_service = PaperService(db)
        self.embedding_engine = EmbeddingEngine()

    def semantic_search(
        self,
        query: str,
        page: int = 1,
        size: int = 20,
        categories: Optional[list[str]] = None,
        authors: Optional[list[str]] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
    ) -> tuple[list[Paper], int, float]:
        start_time = time.time()

        query_emb = self.embedding_engine.encode_bert([query])[0]
        faiss_results = self.embedding_engine.search(query_emb, top_k=size * 3)

        if not faiss_results:
            elapsed = (time.time() - start_time) * 1000
            return [], 0, elapsed

        paper_ids = [uuid.UUID(pid) for pid, _ in faiss_results]
        papers = (
            self.db.query(Paper)
            .filter(Paper.id.in_(paper_ids))
            .all()
        )
        paper_map = {str(p.id): p for p in papers}

        scored_papers = []
        for pid, score in faiss_results:
            p = paper_map.get(pid)
            if p:
                if categories and not any(c.name in categories for c in p.categories):
                    continue
                if authors and not any(a.name in authors for a in p.authors):
                    continue
                scored_papers.append((p, score))

        total = len(scored_papers)
        offset = (page - 1) * size
        scored_papers = scored_papers[offset:offset + size]

        elapsed = (time.time() - start_time) * 1000
        return [p for p, _ in scored_papers], total, elapsed

    def hybrid_search(
        self,
        query: str,
        page: int = 1,
        size: int = 20,
        categories: Optional[list[str]] = None,
        authors: Optional[list[str]] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
    ) -> tuple[list[Paper], int, float]:
        start_time = time.time()

        query_emb = self.embedding_engine.encode_bert([query])[0]
        faiss_results = self.embedding_engine.search(query_emb, top_k=size * 2)
        faiss_ids = {uuid.UUID(pid) for pid, _ in faiss_results}

        text_results, text_total = self.paper_service.search(
            query, page=1, size=size * 2,
            categories=categories, authors=authors,
            date_from=date_from, date_to=date_to,
        )

        combined = {}
        for pid, score in faiss_results:
            combined[pid] = score * 0.7

        for paper in text_results:
            pid = str(paper.id)
            if pid in combined:
                combined[pid] += 0.3
            else:
                combined[pid] = 0.3

        all_ids = list(combined.keys())
        scored = sorted(
            [(uuid.UUID(pid), score) for pid, score in combined.items()],
            key=lambda x: x[1],
            reverse=True,
        )

        total = len(scored)
        offset = (page - 1) * size
        paged = scored[offset:offset + size]

        papers = []
        for pid, score in paged:
            p = self.paper_service.get_by_id(pid)
            if p:
                papers.append(p)

        elapsed = (time.time() - start_time) * 1000
        return papers, total, elapsed

    def search_by_author(self, author_name: str, page: int = 1,
                          size: int = 20) -> tuple[list[Paper], int]:
        q = self.db.query(Paper).join(PaperAuthor).filter(
            PaperAuthor.name.ilike(f"%{author_name}%")
        )
        total = q.count()
        papers = q.offset((page - 1) * size).limit(size).all()
        return papers, total

    def search_by_category(self, category: str, page: int = 1,
                            size: int = 20) -> tuple[list[Paper], int]:
        cat = self.db.query(PaperCategory).filter(
            PaperCategory.name.ilike(f"%{category}%")
        ).first()
        if not cat:
            return [], 0
        q = self.db.query(Paper).join(PaperCategory.papers)
        total = q.count()
        papers = q.offset((page - 1) * size).limit(size).all()
        return papers, total
