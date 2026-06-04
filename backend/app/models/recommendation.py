import uuid
from datetime import datetime

from sqlalchemy import Column, String, Text, Integer, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from app.database import Base


class RecommendationLog(Base):
    __tablename__ = "recommendation_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    paper_id = Column(UUID(as_uuid=True), ForeignKey("papers.id", ondelete="CASCADE"), nullable=False)
    score = Column(Float, nullable=False)
    rank = Column(Integer, nullable=False)
    strategy = Column(String(50), nullable=False)
    # strategy: 'content_based', 'collaborative', 'hybrid', 'trending', 'freshness'
    explainability_data = Column(JSONB, nullable=True)
    clicked = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="recommendation_logs")
    paper = relationship("Paper")


class RecommendationExplanation(Base):
    __tablename__ = "recommendation_explanations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    paper_id = Column(UUID(as_uuid=True), ForeignKey("papers.id", ondelete="CASCADE"), nullable=False)
    explanation_type = Column(String(50), nullable=False)
    # explanation_type: 'similar_paper', 'similar_topic', 'similar_author',
    #                   'similar_user', 'trending', 'freshness', 'hybrid'
    similar_item_id = Column(UUID(as_uuid=True), nullable=True)
    similarity_score = Column(Float, nullable=True)
    contribution_description = Column(Text, nullable=True)
    details = Column(JSONB, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
