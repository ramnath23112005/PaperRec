import uuid
import logging
from collections import defaultdict, Counter
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from app.models.paper import Paper, PaperCategory
from app.models.user import User, UserInteraction, SavedPaper
from app.models.recommendation import RecommendationLog
from app.services.paper_service import PaperService

logger = logging.getLogger(__name__)


class AnalyticsService:
    def __init__(self, db: Session):
        self.db = db
        self.paper_service = PaperService(db)

    def get_overview(self) -> dict:
        total_papers = self.db.query(Paper).count()
        total_users = self.db.query(User).count()
        total_categories = self.db.query(PaperCategory).count()
        total_interactions = self.db.query(UserInteraction).count()

        avg_papers_per_user = 0
        if total_users > 0:
            saved_count = self.db.query(SavedPaper.user_id).distinct().count()
            avg_papers_per_user = saved_count / total_users if saved_count else 0

        return {
            "total_papers": total_papers,
            "total_users": total_users,
            "total_categories": total_categories,
            "total_interactions": total_interactions,
            "avg_papers_per_user": round(avg_papers_per_user, 2),
        }

    def get_trending_topics(self, limit: int = 10) -> list[dict]:
        seven_days_ago = datetime.utcnow() - timedelta(days=7)
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)

        recent_cats = (
            self.db.query(
                PaperCategory.name,
                func.count(Paper.id).label("count"),
                func.avg(Paper.citation_count).label("avg_cit"),
            )
            .select_from(PaperCategory)
            .join(PaperCategory.papers)
            .filter(Paper.published_date >= thirty_days_ago)
            .group_by(PaperCategory.name)
            .order_by(desc("count"))
            .limit(limit)
            .all()
        )

        topics = []
        for row in recent_cats:
            topics.append({
                "topic": row.name,
                "paper_count": row.count,
                "avg_citations": round(float(row.avg_cit or 0), 2),
                "growth_rate": 0.0,
                "trend_score": round(float(row.count) * (float(row.avg_cit or 0) + 1), 2),
            })

        return topics

    def get_trending_papers(self, limit: int = 10) -> list[dict]:
        seven_days_ago = datetime.utcnow() - timedelta(days=7)

        papers = (
            self.db.query(
                Paper.id,
                Paper.title,
                Paper.citation_count,
                func.count(UserInteraction.id).label("interactions"),
            )
            .outerjoin(UserInteraction, Paper.id == UserInteraction.paper_id)
            .filter(UserInteraction.created_at >= seven_days_ago)
            .group_by(Paper.id, Paper.title, Paper.citation_count)
            .order_by(desc("interactions"), desc(Paper.citation_count))
            .limit(limit)
            .all()
        )

        return [
            {
                "paper_id": row.id,
                "title": row.title,
                "citation_count": row.citation_count,
                "recent_interactions": row.interactions,
                "trend_score": round(float(row.interactions * 2 + row.citation_count), 2),
            }
            for row in papers
        ]

    def get_recommendation_metrics(self) -> dict:
        total_recs = self.db.query(RecommendationLog).count()
        clicked = self.db.query(RecommendationLog).filter(
            RecommendationLog.clicked == True
        ).count()

        ctr = clicked / total_recs if total_recs > 0 else 0

        strategy_counts = (
            self.db.query(
                RecommendationLog.strategy,
                func.count(RecommendationLog.id),
            )
            .group_by(RecommendationLog.strategy)
            .all()
        )

        return {
            "precision_at_1": 0.0,
            "precision_at_5": 0.0,
            "precision_at_10": 0.0,
            "recall_at_5": 0.0,
            "recall_at_10": 0.0,
            "mean_avg_precision": 0.0,
            "ndcg_at_5": 0.0,
            "ndcg_at_10": 0.0,
            "total_recommendations": total_recs,
            "click_through_rate": round(ctr, 4),
            "strategy_breakdown": {s: c for s, c in strategy_counts},
        }

    def get_user_engagement(self) -> dict:
        now = datetime.utcnow()
        seven_days_ago = now - timedelta(days=7)
        thirty_days_ago = now - timedelta(days=30)

        total_users = self.db.query(User).count()
        active_7d = (
            self.db.query(UserInteraction.user_id)
            .filter(UserInteraction.created_at >= seven_days_ago)
            .distinct()
            .count()
        )
        active_30d = (
            self.db.query(UserInteraction.user_id)
            .filter(UserInteraction.created_at >= thirty_days_ago)
            .distinct()
            .count()
        )

        total_saved = self.db.query(SavedPaper).count()
        total_interactions = self.db.query(UserInteraction).count()

        interaction_breakdown = (
            self.db.query(
                UserInteraction.interaction_type,
                func.count(UserInteraction.id),
            )
            .group_by(UserInteraction.interaction_type)
            .all()
        )

        return {
            "total_users": total_users,
            "active_users_7d": active_7d,
            "active_users_30d": active_30d,
            "avg_sessions_per_user": round(active_30d / max(total_users, 1), 2),
            "avg_session_duration": 0.0,
            "total_papers_saved": total_saved,
            "total_interactions": total_interactions,
            "interaction_breakdown": {t: c for t, c in interaction_breakdown},
        }
