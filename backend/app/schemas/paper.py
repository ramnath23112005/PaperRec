import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class AuthorSchema(BaseModel):
    name: str
    affiliation: Optional[str] = None
    order: int = 0

    class Config:
        from_attributes = True


class CategorySchema(BaseModel):
    name: str
    description: Optional[str] = None

    class Config:
        from_attributes = True


class PaperCreate(BaseModel):
    arxiv_id: Optional[str] = None
    title: str
    abstract: str
    authors: list[AuthorSchema] = []
    categories: list[str] = []
    published_date: datetime
    updated_date: Optional[datetime] = None
    citation_count: int = 0
    pdf_url: Optional[str] = None
    source_url: Optional[str] = None
    doi: Optional[str] = None


class PaperResponse(BaseModel):
    id: uuid.UUID
    arxiv_id: Optional[str]
    title: str
    abstract: str
    authors: list[AuthorSchema] = []
    categories: list[str] = []
    published_date: datetime
    citation_count: int
    pdf_url: Optional[str]
    source_url: Optional[str]
    doi: Optional[str]

    class Config:
        from_attributes = True


class PaperListResponse(BaseModel):
    total: int
    page: int
    size: int
    results: list[PaperResponse]


class PaperSearchResponse(BaseModel):
    total: int
    page: int
    size: int
    query: str
    results: list[PaperResponse]
    search_time_ms: float


class PaperDetailResponse(PaperResponse):
    embedding_similarity: Optional[float] = None
    recommendation_reason: Optional[str] = None
    similar_papers: list[PaperResponse] = []
