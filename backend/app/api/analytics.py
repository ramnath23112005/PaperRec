from fastapi import APIRouter, Depends, Query

from app.schemas.analytics import (
    AnalyticsOverview, TopicTrend, TrendingPaper,
    RecommendationMetrics, UserEngagementMetrics,
)
from app.utils.dependencies import get_analytics_service
from app.services.analytics_service import AnalyticsService
from app.utils.auth import get_current_user
from app.models.user import User

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/overview", response_model=AnalyticsOverview)
async def get_overview(
    current_user: User = Depends(get_current_user),
    analytics_service: AnalyticsService = Depends(get_analytics_service),
):
    overview = analytics_service.get_overview()
    topics = analytics_service.get_trending_topics()
    trending = analytics_service.get_trending_papers()
    rec_metrics = analytics_service.get_recommendation_metrics()
    engagement = analytics_service.get_user_engagement()

    return AnalyticsOverview(
        **overview,
        recommendation_metrics=RecommendationMetrics(**rec_metrics),
        top_topics=[TopicTrend(**t) for t in topics],
        trending_papers=[TrendingPaper(**t) for t in trending],
        user_engagement=UserEngagementMetrics(**engagement),
    )


@router.get("/topics", response_model=list[TopicTrend])
async def get_trending_topics(
    limit: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    analytics_service: AnalyticsService = Depends(get_analytics_service),
):
    topics = analytics_service.get_trending_topics(limit=limit)
    return [TopicTrend(**t) for t in topics]


@router.get("/trending-papers", response_model=list[TrendingPaper])
async def get_trending_papers(
    limit: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    analytics_service: AnalyticsService = Depends(get_analytics_service),
):
    papers = analytics_service.get_trending_papers(limit=limit)
    return [TrendingPaper(**p) for p in papers]


@router.get("/metrics", response_model=RecommendationMetrics)
async def get_metrics(
    current_user: User = Depends(get_current_user),
    analytics_service: AnalyticsService = Depends(get_analytics_service),
):
    metrics = analytics_service.get_recommendation_metrics()
    return RecommendationMetrics(**metrics)


@router.get("/engagement", response_model=UserEngagementMetrics)
async def get_engagement(
    current_user: User = Depends(get_current_user),
    analytics_service: AnalyticsService = Depends(get_analytics_service),
):
    engagement = analytics_service.get_user_engagement()
    return UserEngagementMetrics(**engagement)
