import uuid
from datetime import datetime

from sqlalchemy import Column, String, Text, Integer, Float, Boolean, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(200), nullable=True)
    affiliation = Column(String(300), nullable=True)
    research_interests = Column(ARRAY(String), default=[])
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    interests = relationship("UserInterest", back_populates="user", cascade="all, delete-orphan")
    interactions = relationship("UserInteraction", back_populates="user", cascade="all, delete-orphan")
    saved_papers = relationship("SavedPaper", back_populates="user", cascade="all, delete-orphan")
    recommendation_logs = relationship("RecommendationLog", back_populates="user", cascade="all, delete-orphan")


class UserInterest(Base):
    __tablename__ = "user_interests"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    category_id = Column(UUID(as_uuid=True), ForeignKey("categories.id", ondelete="CASCADE"), nullable=True)
    topic = Column(String(200), nullable=False)
    weight = Column(Float, default=1.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="interests")

    __table_args__ = (
        UniqueConstraint("user_id", "topic", name="uq_user_topic"),
    )


class UserInteraction(Base):
    __tablename__ = "user_interactions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    paper_id = Column(UUID(as_uuid=True), ForeignKey("papers.id", ondelete="CASCADE"), nullable=False)
    interaction_type = Column(String(50), nullable=False)
    # interaction_type: 'view', 'click', 'save', 'like', 'dislike', 'share', 'read'
    duration_seconds = Column(Integer, nullable=True)
    rating = Column(Integer, nullable=True)
    source = Column(String(50), nullable=True)
    # source: 'search', 'recommendation', 'browse', 'external'
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="interactions")
    paper = relationship("Paper", back_populates="interactions")

    __table_args__ = (
        UniqueConstraint("user_id", "paper_id", "interaction_type", "created_at",
                         name="uq_user_paper_interaction"),
    )


class SavedPaper(Base):
    __tablename__ = "saved_papers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    paper_id = Column(UUID(as_uuid=True), ForeignKey("papers.id", ondelete="CASCADE"), nullable=False)
    note = Column(Text, nullable=True)
    tags = Column(ARRAY(String), default=[])
    folder = Column(String(100), default="default")
    saved_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="saved_papers")
    paper = relationship("Paper", back_populates="saved_by")

    __table_args__ = (
        UniqueConstraint("user_id", "paper_id", name="uq_user_saved_paper"),
    )
