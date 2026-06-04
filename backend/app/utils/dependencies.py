from fastapi import Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.paper_service import PaperService
from app.services.recommendation_service import RecommendationService
from app.services.search_service import SearchService
from app.services.analytics_service import AnalyticsService
from app.services.user_service import UserService
from app.services.arxiv_service import ArxivImportService


def get_paper_service(db: Session = Depends(get_db)) -> PaperService:
    return PaperService(db)


def get_recommendation_service(db: Session = Depends(get_db)) -> RecommendationService:
    return RecommendationService(db)


def get_search_service(db: Session = Depends(get_db)) -> SearchService:
    return SearchService(db)


def get_analytics_service(db: Session = Depends(get_db)) -> AnalyticsService:
    return AnalyticsService(db)


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    return UserService(db)


def get_arxiv_service() -> ArxivImportService:
    return ArxivImportService()
