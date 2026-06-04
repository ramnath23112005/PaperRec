from app.schemas.paper import (
    PaperCreate, PaperResponse, PaperListResponse,
    PaperSearchResponse, PaperDetailResponse,
)
from app.schemas.user import (
    UserCreate, UserResponse, UserUpdate,
    UserInterestCreate, UserInterestResponse,
    UserInteractionCreate, UserInteractionResponse,
    SavedPaperCreate, SavedPaperResponse,
    LoginRequest, TokenResponse,
)
from app.schemas.recommendation import (
    RecommendationResponse, RecommendationExplanationResponse,
    RecommendationFeedbackRequest,
    HybridRecommendationRequest,
)
from app.schemas.analytics import (
    AnalyticsOverview, TopicTrend, TrendingPaper,
    RecommendationMetrics, UserEngagementMetrics,
)

__all__ = [
    "PaperCreate", "PaperResponse", "PaperListResponse",
    "PaperSearchResponse", "PaperDetailResponse",
    "UserCreate", "UserResponse", "UserUpdate",
    "UserInterestCreate", "UserInterestResponse",
    "UserInteractionCreate", "UserInteractionResponse",
    "SavedPaperCreate", "SavedPaperResponse",
    "LoginRequest", "TokenResponse",
    "RecommendationResponse", "RecommendationExplanationResponse",
    "RecommendationFeedbackRequest", "HybridRecommendationRequest",
    "AnalyticsOverview", "TopicTrend", "TrendingPaper",
    "RecommendationMetrics", "UserEngagementMetrics",
]
