import uuid
import logging
from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.models.paper import Paper, PaperAuthor, PaperCategory, paper_categories

logger = logging.getLogger(__name__)


class PaperService:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, paper_id: uuid.UUID) -> Optional[Paper]:
        return self.db.query(Paper).filter(Paper.id == paper_id).first()

    def get_by_arxiv_id(self, arxiv_id: str) -> Optional[Paper]:
        return self.db.query(Paper).filter(Paper.arxiv_id == arxiv_id).first()

    def create(self, title: str, abstract: str, published_date: datetime,
               authors: list[dict], categories: list[str],
               arxiv_id: str = None, citation_count: int = 0,
               pdf_url: str = None, source_url: str = None,
               doi: str = None) -> Paper:
        paper = Paper(
            arxiv_id=arxiv_id,
            title=title,
            abstract=abstract,
            published_date=published_date,
            citation_count=citation_count,
            pdf_url=pdf_url,
            source_url=source_url,
            doi=doi,
        )
        self.db.add(paper)
        self.db.flush()

        for i, author_data in enumerate(authors):
            author = PaperAuthor(
                name=author_data["name"],
                paper_id=paper.id,
                affiliation=author_data.get("affiliation"),
                order=i,
            )
            self.db.add(author)

        for cat_name in categories:
            category = self.db.query(PaperCategory).filter(
                PaperCategory.name == cat_name
            ).first()
            if not category:
                category = PaperCategory(name=cat_name)
                self.db.add(category)
                self.db.flush()
            paper.categories.append(category)

        self.db.commit()
        self.db.refresh(paper)
        return paper

    def bulk_create(self, papers_data: list[dict]) -> list[Paper]:
        created = []
        for data in papers_data:
            existing = None
            if data.get("arxiv_id"):
                existing = self.get_by_arxiv_id(data["arxiv_id"])
            if existing:
                created.append(existing)
                continue
            paper = self.create(**data)
            created.append(paper)
        return created

    def search(self, query: str, page: int = 1, size: int = 20,
               categories: Optional[list[str]] = None,
               authors: Optional[list[str]] = None,
               date_from: Optional[datetime] = None,
               date_to: Optional[datetime] = None,
               sort_by: str = "relevance") -> tuple[list[Paper], int]:
        q = self.db.query(Paper)

        if query:
            search_filter = or_(
                Paper.title.ilike(f"%{query}%"),
                Paper.abstract.ilike(f"%{query}%"),
            )
            q = q.filter(search_filter)

        if categories:
            q = q.join(paper_categories).join(PaperCategory).filter(
                PaperCategory.name.in_(categories)
            )

        if authors:
            q = q.join(PaperAuthor).filter(PaperAuthor.name.in_(authors))

        if date_from:
            q = q.filter(Paper.published_date >= date_from)
        if date_to:
            q = q.filter(Paper.published_date <= date_to)

        total = q.count()

        if sort_by == "date":
            q = q.order_by(Paper.published_date.desc())
        elif sort_by == "citations":
            q = q.order_by(Paper.citation_count.desc())
        else:
            q = q.order_by(Paper.published_date.desc())

        papers = q.offset((page - 1) * size).limit(size).all()
        return papers, total

    def list_all(self, page: int = 1, size: int = 20,
                 sort_by: str = "date") -> tuple[list[Paper], int]:
        q = self.db.query(Paper)
        total = q.count()

        if sort_by == "date":
            q = q.order_by(Paper.published_date.desc())
        elif sort_by == "citations":
            q = q.order_by(Paper.citation_count.desc())
        else:
            q = q.order_by(Paper.published_date.desc())

        papers = q.offset((page - 1) * size).limit(size).all()
        return papers, total

    def get_trending(self, limit: int = 20) -> list[Paper]:
        return (
            self.db.query(Paper)
            .order_by(Paper.citation_count.desc())
            .limit(limit)
            .all()
        )

    def update_citations(self, paper_id: uuid.UUID, count: int):
        paper = self.get_by_id(paper_id)
        if paper:
            paper.citation_count = count
            self.db.commit()

    def get_or_create_category(self, name: str) -> PaperCategory:
        cat = self.db.query(PaperCategory).filter(PaperCategory.name == name).first()
        if not cat:
            cat = PaperCategory(name=name)
            self.db.add(cat)
            self.db.commit()
            self.db.refresh(cat)
        return cat
