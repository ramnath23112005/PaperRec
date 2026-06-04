import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.schemas.paper import PaperResponse


class SimilarityExplanation(BaseModel):
    explanation_type: str
    similar_paper_title: Optional[str] = None
    similar_paper_id: Optional[uuid.UUID] = None
    similarity_score: float = 0.0
    contribution_description: Optional[str] = None


class RecommendationResponse(BaseModel):
    paper: PaperResponse
    score: float
    rank: int
    strategy: str
    explanations: list[SimilarityExplanation] = []


class RecommendationExplanationResponse(BaseModel):
    id: uuid.UUID
    paper_id: uuid.UUID
    explanation_type: str
    similar_item_id: Optional[uuid.UUID]
    similarity_score: Optional[float]
    contribution_description: Optional[str]

    class Config:
        from_attributes = True


class RecommendationFeedbackRequest(BaseModel):
    recommendation_id: uuid.UUID
    clicked: bool = True


class HybridRecommendationRequest(BaseModel):
    content_weight: float = 0.4
    collaborative_weight: float = 0.3
    trending_weight: float = 0.2
    freshness_weight: float = 0.1
    top_k: int = 20
