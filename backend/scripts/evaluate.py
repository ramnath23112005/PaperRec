"""
Evaluation script: computes Precision@K, Recall@K, MAP, NDCG.

Usage:
    python -m scripts.evaluate
"""
import logging
import sys
import os
import random

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from app.database import SessionLocal
from app.models.user import UserInteraction
from app.ml.evaluation import RecommenderEvaluator
from app.ml.embedding_engine import EmbeddingEngine
from app.ml.content_based import ContentBasedRecommender
from app.ml.collaborative import CollaborativeRecommender


def evaluate():
    db = SessionLocal()
    try:
        interactions = (
            db.query(
                UserInteraction.user_id,
                UserInteraction.paper_id,
                UserInteraction.duration_seconds,
                UserInteraction.rating,
            )
            .all()
        )

        user_papers: dict[str, set[str]] = {}
        for row in interactions:
            uid = str(row.user_id)
            pid = str(row.paper_id)
            if uid not in user_papers:
                user_papers[uid] = set()
            user_papers[uid].add(pid)

        logger.info(f"Loaded {len(interactions)} interactions for {len(user_papers)} users")

        users_with_enough = {u: p for u, p in user_papers.items() if len(p) >= 5}
        logger.info(f"{len(users_with_enough)} users have >=5 interactions")

        if not users_with_enough:
            logger.warning("Not enough data for evaluation. Need users with >=5 interactions.")
            return

        # Build recommender function for CV
        engine = EmbeddingEngine()
        cb = ContentBasedRecommender(engine)

        all_interactions_list = [
            {"user_id": uid, "paper_id": pid, "weight": 1.0}
            for uid, papers in user_papers.items()
            for pid in papers
        ]
        collab = CollaborativeRecommender()
        collab.fit(all_interactions_list)

        def recommender_fn(user_id: str, train_set: set[str]) -> list[tuple[str, float]]:
            recs = cb.recommend_by_history(
                list(train_set), top_k=20
            )
            if collab._fitted and user_id in collab.user_map:
                collab_recs = collab.recommend_for_user(user_id, top_k=10)
                recs.extend(collab_recs)
            recs.sort(key=lambda x: x[1], reverse=True)
            return recs[:20]

        # Cross-validation
        metrics = RecommenderEvaluator.cross_validate(
            users_with_enough,
            recommender_fn,
            test_ratio=0.2,
            ks=[5, 10, 20],
        )

        logger.info("=" * 50)
        logger.info("RECOMMENDATION SYSTEM EVALUATION RESULTS")
        logger.info("=" * 50)
        for metric, value in metrics.items():
            logger.info(f"  {metric}: {value:.4f}")
        logger.info("=" * 50)

    finally:
        db.close()


if __name__ == "__main__":
    evaluate()
