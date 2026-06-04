import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class TopicTrend(BaseModel):
    topic: str
    paper_count: int
    avg_citations: float
    growth_rate: float
    trend_score: float


class TrendingPaper(BaseModel):
    paper_id: uuid.UUID
    title: str
    citation_count: int
    recent_interactions: int
    trend_score: float


class RecommendationMetrics(BaseModel):
    precision_at_1: float
    precision_at_5: float
    precision_at_10: float
    recall_at_5: float
    recall_at_10: float
    mean_avg_precision: float
    ndcg_at_5: float
    ndcg_at_10: float
    total_recommendations: int
    click_through_rate: float


class UserEngagementMetrics(BaseModel):
    total_users: int
    active_users_7d: int
    active_users_30d: int
    avg_sessions_per_user: float
    avg_session_duration: float
    total_papers_saved: int
    total_interactions: int
    interaction_breakdown: dict


class AnalyticsOverview(BaseModel):
    total_papers: int
    total_users: int
    total_categories: int
    total_interactions: int
    avg_papers_per_user: float
    recommendation_metrics: RecommendationMetrics
    top_topics: list[TopicTrend]
    trending_papers: list[TrendingPaper]
    user_engagement: UserEngagementMetrics
