import logging
from typing import Optional, Callable

from sqlalchemy.orm import Session

from app.ml.evaluation import RecommenderEvaluator

logger = logging.getLogger(__name__)


class EvaluationService:
    def __init__(self, db: Session):
        self.db = db

    def evaluate_recommendations(
        self,
        relevant_set: set[str],
        recommendations: list[str],
        ks: list[int] = None,
    ) -> dict:
        return RecommenderEvaluator.evaluate(relevant_set, recommendations, ks)

    def run_cross_validation(
        self,
        user_interactions: dict[str, set[str]],
        recommender_fn: Callable,
        test_ratio: float = 0.2,
        ks: list[int] = None,
    ) -> dict:
        return RecommenderEvaluator.cross_validate(
            user_interactions, recommender_fn, test_ratio, ks
        )
