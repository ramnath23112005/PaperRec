import uuid
import logging
from typing import Optional

from sqlalchemy.orm import Session

from app.models.paper import Paper
from app.models.recommendation import RecommendationLog, RecommendationExplanation
from app.services.paper_service import PaperService
from app.services.user_service import UserService
from app.ml import (
    EmbeddingEngine,
    ContentBasedRecommender,
    CollaborativeRecommender,
    HybridRecommender,
)

logger = logging.getLogger(__name__)


class RecommendationService:
    def __init__(self, db: Session):
        self.db = db
        self.paper_service = PaperService(db)
        self.user_service = UserService(db)
        self.embedding_engine = EmbeddingEngine()
        self.content_based = ContentBasedRecommender(self.embedding_engine)
        self.collaborative = CollaborativeRecommender()
        self.hybrid = HybridRecommender(self.content_based, self.collaborative)

    def get_recommendations(
        self,
        user_id: uuid.UUID,
        top_k: int = 20,
        content_weight: Optional[float] = None,
        collaborative_weight: Optional[float] = None,
        trending_weight: Optional[float] = None,
        freshness_weight: Optional[float] = None,
    ) -> list[dict]:
        user = self.user_service.get_by_id(user_id)
        if not user:
            return []

        interests = user.research_interests or []
        interacted_ids = self.user_service.get_interacted_paper_ids(user_id)
        weights_dict = self.user_service.get_interaction_weights(user_id)

        interaction_weights = [weights_dict.get(pid, 1.0) for pid in interacted_ids]

        trending = self.paper_service.get_trending(limit=50)
        trending_papers = [(str(p.id), p.citation_count / 100.0) for p in trending]

        all_interactions = self._get_all_interactions()
        if len(all_interactions) > 5:
            self.collaborative.fit(all_interactions)

        exclude_ids = set(interacted_ids)
        exclude_ids.update(str(s.paper_id) for s in self.user_service.get_saved_papers(user_id))

        recommendations = self.hybrid.recommend(
            user_id=str(user_id),
            user_interests=interests,
            interacted_paper_ids=interacted_ids,
            interaction_weights=interaction_weights,
            exclude_ids=exclude_ids,
            top_k=top_k,
            content_weight=content_weight,
            collaborative_weight=collaborative_weight,
            trending_weight=trending_weight,
            freshness_weight=freshness_weight,
            trending_papers=trending_papers,
        )

        result = []
        for rank, (pid, score, strategy, explanations) in enumerate(recommendations):
            paper = self.paper_service.get_by_id(uuid.UUID(pid))
            if not paper:
                continue

            log = RecommendationLog(
                user_id=user_id,
                paper_id=paper.id,
                score=score,
                rank=rank + 1,
                strategy=strategy,
                explainability_data={"explanations": explanations},
            )
            self.db.add(log)

            result.append({
                "paper": paper,
                "score": score,
                "rank": rank + 1,
                "strategy": strategy,
                "explanations": explanations,
            })

        self.db.commit()
        return result

    def explain_recommendation(
        self,
        user_id: uuid.UUID,
        paper_id: uuid.UUID,
    ) -> list[dict]:
        user = self.user_service.get_by_id(user_id)
        interacted_ids = self.user_service.get_interacted_paper_ids(user_id)

        return self.hybrid.explain_recommendation(
            paper_id=str(paper_id),
            user_interests=user.research_interests if user else [],
            interacted_paper_ids=interacted_ids,
        )

    def log_feedback(self, recommendation_id: uuid.UUID, clicked: bool):
        log = self.db.query(RecommendationLog).filter(
            RecommendationLog.id == recommendation_id
        ).first()
        if log:
            log.clicked = clicked
            self.db.commit()

    def _get_all_interactions(self) -> list[dict]:
        from app.models.user import UserInteraction
        rows = (
            self.db.query(
                UserInteraction.user_id,
                UserInteraction.paper_id,
                UserInteraction.duration_seconds,
                UserInteraction.rating,
            )
            .all()
        )
        interactions = []
        for row in rows:
            weight = 1.0
            if row.duration_seconds and row.duration_seconds > 30:
                weight += min(row.duration_seconds / 300, 2.0)
            if row.rating:
                weight *= row.rating / 3.0
            interactions.append({
                "user_id": str(row.user_id),
                "paper_id": str(row.paper_id),
                "weight": weight,
            })
        return interactions
