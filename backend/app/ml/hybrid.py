import logging
from collections import defaultdict
from datetime import datetime, timedelta
from typing import Optional

from app.config import settings
from app.ml.content_based import ContentBasedRecommender
from app.ml.collaborative import CollaborativeRecommender

logger = logging.getLogger(__name__)


class HybridRecommender:
    def __init__(
        self,
        content_based: ContentBasedRecommender,
        collaborative: CollaborativeRecommender,
    ):
        self.content_based = content_based
        self.collaborative = collaborative

    def recommend(
        self,
        user_id: str,
        user_interests: list[str],
        interacted_paper_ids: list[str],
        interaction_weights: Optional[list[float]] = None,
        exclude_ids: Optional[set[str]] = None,
        top_k: int = 20,
        content_weight: Optional[float] = None,
        collaborative_weight: Optional[float] = None,
        trending_weight: Optional[float] = None,
        freshness_weight: Optional[float] = None,
        trending_papers: Optional[list[tuple[str, float]]] = None,
    ) -> list[tuple[str, float, str, dict]]:
        cw = content_weight if content_weight is not None else settings.CONTENT_WEIGHT
        colw = collaborative_weight if collaborative_weight is not None else settings.COLLABORATIVE_WEIGHT
        tw = trending_weight if trending_weight is not None else settings.TRENDING_WEIGHT
        fw = freshness_weight if freshness_weight is not None else settings.FRESHNESS_WEIGHT

        if interaction_weights is None and interacted_paper_ids:
            interaction_weights = [1.0] * len(interacted_paper_ids)

        exclude = exclude_ids or set()
        exclude.update(interacted_paper_ids)

        scores: dict[str, float] = defaultdict(float)
        explanations: dict[str, list[dict]] = defaultdict(list)
        strategies_used: dict[str, str] = {}

        # 1. Content-based: by interests
        if user_interests and cw > 0:
            interest_recs = self.content_based.recommend_by_interests(
                user_interests, top_k=top_k * 2, exclude_ids=exclude
            )
            for pid, score in interest_recs:
                scores[pid] += score * cw
                explanations[pid].append({
                    "strategy": "content_interest",
                    "score": score,
                    "weight": cw,
                })
                strategies_used[pid] = "content_based"

        # 2. Content-based: by reading history
        if interacted_paper_ids and cw > 0:
            history_recs = self.content_based.recommend_by_history(
                interacted_paper_ids, interaction_weights, top_k=top_k * 2
            )
            for pid, score in history_recs:
                scores[pid] += score * cw * 1.2
                explanations[pid].append({
                    "strategy": "content_history",
                    "score": score,
                    "weight": cw * 1.2,
                })
                strategies_used[pid] = "content_based"

        # 3. Collaborative: user-based
        if colw > 0:
            collab_recs = self.collaborative.recommend_for_user(
                user_id, top_k=top_k * 2, exclude_ids=exclude
            )
            for pid, score in collab_recs:
                normalized_score = 1.0 / (1.0 + np.exp(-score)) if score != 0 else 0
                scores[pid] += normalized_score * colw
                explanations[pid].append({
                    "strategy": "collaborative",
                    "score": normalized_score,
                    "weight": colw,
                })
                if pid not in strategies_used:
                    strategies_used[pid] = "collaborative"

        # 4. Collaborative: similar users
        if colw > 0:
            sim_user_recs = self.collaborative.recommend_by_user_similarity(
                user_id, top_k=top_k, exclude_ids=exclude
            )
            for pid, score in sim_user_recs:
                normalized_score = 1.0 / (1.0 + np.exp(-score))
                scores[pid] += normalized_score * colw * 0.8
                explanations[pid].append({
                    "strategy": "similar_users",
                    "score": normalized_score,
                    "weight": colw * 0.8,
                })
                if pid not in strategies_used:
                    strategies_used[pid] = "collaborative"

        self._add_trending_and_freshness(
            scores, explanations, strategies_used,
            tw, fw, trending_papers, exclude
        )

        scored = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        result = []
        for pid, score in scored[:top_k]:
            strategy = strategies_used.get(pid, "hybrid")
            exp = explanations.get(pid, [])
            result.append((pid, score, strategy, exp))

        return result

    def _add_trending_and_freshness(
        self,
        scores: dict,
        explanations: dict,
        strategies_used: dict,
        tw: float,
        fw: float,
        trending_papers: Optional[list[tuple[str, float]]],
        exclude: set,
    ):
        if trending_papers and tw > 0:
            for pid, trend_score in trending_papers:
                if pid in exclude:
                    continue
                scores[pid] += trend_score * tw
                explanations[pid].append({
                    "strategy": "trending",
                    "score": trend_score,
                    "weight": tw,
                })
                if pid not in strategies_used:
                    strategies_used[pid] = "trending"

    def explain_recommendation(
        self,
        paper_id: str,
        user_interests: list[str],
        interacted_paper_ids: list[str],
    ) -> list[dict]:
        explanations = []

        if interacted_paper_ids:
            for hist_id in interacted_paper_ids[:5]:
                exp = self.content_based.get_explanation(paper_id, hist_id)
                if exp["similarity_score"] > 0.3:
                    explanations.append(exp)

        return explanations


import numpy as np
