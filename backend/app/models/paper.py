import uuid
from datetime import datetime

from sqlalchemy import Column, String, Text, Integer, Float, DateTime, ForeignKey, Table
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship

from app.database import Base

paper_categories = Table(
    "paper_categories",
    Base.metadata,
    Column("paper_id", UUID(as_uuid=True), ForeignKey("papers.id", ondelete="CASCADE"), primary_key=True),
    Column("category_id", UUID(as_uuid=True), ForeignKey("categories.id", ondelete="CASCADE"), primary_key=True),
)


class PaperCategory(Base):
    __tablename__ = "categories"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    papers = relationship("Paper", secondary=paper_categories, back_populates="categories")


class PaperAuthor(Base):
    __tablename__ = "authors"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(200), nullable=False, index=True)
    paper_id = Column(UUID(as_uuid=True), ForeignKey("papers.id", ondelete="CASCADE"), nullable=False)
    affiliation = Column(String(300), nullable=True)
    order = Column(Integer, default=0)

    paper = relationship("Paper", back_populates="authors")


class Paper(Base):
    __tablename__ = "papers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    arxiv_id = Column(String(50), unique=True, nullable=True, index=True)
    title = Column(String(500), nullable=False)
    abstract = Column(Text, nullable=False)
    published_date = Column(DateTime, nullable=False, index=True)
    updated_date = Column(DateTime, nullable=True)
    citation_count = Column(Integer, default=0)
    reference_count = Column(Integer, default=0)
    pdf_url = Column(String(500), nullable=True)
    source_url = Column(String(500), nullable=True)
    comment = Column(Text, nullable=True)
    journal_ref = Column(String(300), nullable=True)
    doi = Column(String(200), nullable=True)

    embedding_raw = Column(ARRAY(Float), nullable=True)
    embedding_tfidf = Column(ARRAY(Float), nullable=True)
    faiss_id = Column(Integer, nullable=True, unique=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    authors = relationship("PaperAuthor", back_populates="paper", cascade="all, delete-orphan",
                           order_by="PaperAuthor.order")
    categories = relationship("PaperCategory", secondary=paper_categories, back_populates="papers")
    interactions = relationship("UserInteraction", back_populates="paper", cascade="all, delete-orphan")
    saved_by = relationship("SavedPaper", back_populates="paper", cascade="all, delete-orphan")

    @property
    def category_names(self) -> list[str]:
        return [c.name for c in self.categories]

    @property
    def author_names(self) -> list[str]:
        return [a.name for a in self.authors]
