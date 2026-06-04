import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from app.schemas.recommendation import (
    RecommendationResponse,
    RecommendationFeedbackRequest,
    HybridRecommendationRequest,
)
from app.schemas.paper import PaperResponse
from app.utils.dependencies import get_recommendation_service
from app.services.recommendation_service import RecommendationService
from app.utils.auth import get_current_user
from app.models.user import User

router = APIRouter(prefix="/api/recommendations", tags=["Recommendations"])


@router.get("", response_model=list[RecommendationResponse])
async def get_recommendations(
    top_k: int = Query(20, ge=1, le=100),
    content_weight: Optional[float] = Query(None, ge=0.0, le=1.0),
    collaborative_weight: Optional[float] = Query(None, ge=0.0, le=1.0),
    trending_weight: Optional[float] = Query(None, ge=0.0, le=1.0),
    freshness_weight: Optional[float] = Query(None, ge=0.0, le=1.0),
    current_user: User = Depends(get_current_user),
    rec_service: RecommendationService = Depends(get_recommendation_service),
):
    recommendations = rec_service.get_recommendations(
        user_id=current_user.id,
        top_k=top_k,
        content_weight=content_weight,
        collaborative_weight=collaborative_weight,
        trending_weight=trending_weight,
        freshness_weight=freshness_weight,
    )

    result = []
    for rec in recommendations:
        paper = rec["paper"]
        explanations = []
        for exp in rec.get("explanations", []):
            explanations.append({
                "explanation_type": exp.get("strategy", "hybrid"),
                "similar_paper_title": None,
                "similar_paper_id": exp.get("similar_paper_id"),
                "similarity_score": exp.get("score", 0.0),
                "contribution_description": exp.get("contribution_description", None),
            })

        result.append(RecommendationResponse(
            paper=PaperResponse.model_validate(paper),
            score=rec["score"],
            rank=rec["rank"],
            strategy=rec["strategy"],
            explanations=explanations,
        ))

    return result


@router.get("/explain/{paper_id}", response_model=list[dict])
async def explain_recommendation(
    paper_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    rec_service: RecommendationService = Depends(get_recommendation_service),
):
    explanations = rec_service.explain_recommendation(
        user_id=current_user.id,
        paper_id=paper_id,
    )
    return explanations


@router.post("/feedback")
async def feedback(
    data: RecommendationFeedbackRequest,
    rec_service: RecommendationService = Depends(get_recommendation_service),
):
    rec_service.log_feedback(data.recommendation_id, data.clicked)
    return {"status": "ok"}
