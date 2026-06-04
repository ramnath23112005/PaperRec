import logging
from typing import Optional

import numpy as np

logger = logging.getLogger(__name__)


class RecommenderEvaluator:
    @staticmethod
    def precision_at_k(relevant: set[str], recommended: list[str], k: int) -> float:
        if k <= 0 or not recommended:
            return 0.0
        top_k = recommended[:k]
        hits = sum(1 for pid in top_k if pid in relevant)
        return hits / min(k, len(top_k))

    @staticmethod
    def recall_at_k(relevant: set[str], recommended: list[str], k: int) -> float:
        if not relevant or not recommended:
            return 0.0
        top_k = recommended[:k]
        hits = sum(1 for pid in top_k if pid in relevant)
        return hits / len(relevant)

    @staticmethod
    def average_precision(relevant: set[str], recommended: list[str]) -> float:
        if not relevant:
            return 0.0
        precisions = []
        hits = 0
        for i, pid in enumerate(recommended):
            if pid in relevant:
                hits += 1
                precisions.append(hits / (i + 1))
        return np.mean(precisions) if precisions else 0.0

    @staticmethod
    def mean_average_precision(
        query_relevant: list[set[str]],
        query_recommended: list[list[str]],
    ) -> float:
        if not query_relevant:
            return 0.0
        aps = []
        for rel, rec in zip(query_relevant, query_recommended):
            aps.append(RecommenderEvaluator.average_precision(rel, rec))
        return np.mean(aps)

    @staticmethod
    def ndcg_at_k(relevant: set[str], recommended: list[str], k: int) -> float:
        if k <= 0 or not recommended:
            return 0.0
        top_k = recommended[:k]
        dcg = 0.0
        for i, pid in enumerate(top_k):
            if pid in relevant:
                dcg += 1.0 / np.log2(i + 2)

        ideal_hits = min(len(relevant), len(top_k))
        idcg = sum(1.0 / np.log2(i + 2) for i in range(ideal_hits))
        return dcg / idcg if idcg > 0 else 0.0

    @staticmethod
    def evaluate(
        relevant_set: set[str],
        recommendations: list[str],
        ks: list[int] = None,
    ) -> dict:
        if ks is None:
            ks = [1, 5, 10, 20]

        metrics = {}
        for k in ks:
            metrics[f"precision@{k}"] = RecommenderEvaluator.precision_at_k(
                relevant_set, recommendations, k
            )
            metrics[f"recall@{k}"] = RecommenderEvaluator.recall_at_k(
                relevant_set, recommendations, k
            )
            metrics[f"ndcg@{k}"] = RecommenderEvaluator.ndcg_at_k(
                relevant_set, recommendations, k
            )
        metrics["map"] = RecommenderEvaluator.average_precision(
            relevant_set, recommendations
        )
        return metrics

    @staticmethod
    def cross_validate(
        all_interactions: dict[str, set[str]],
        recommender_fn,
        test_ratio: float = 0.2,
        ks: list[int] = None,
    ) -> dict:
        import random

        if ks is None:
            ks = [5, 10, 20]

        all_metrics = {f"precision@{k}": [] for k in ks}
        all_metrics.update({f"recall@{k}": [] for k in ks})
        all_metrics.update({f"ndcg@{k}": [] for k in ks})
        all_metrics["map"] = []

        for user_id, papers in all_interactions.items():
            if len(papers) < 5:
                continue
            papers_list = list(papers)
            random.shuffle(papers_list)
            split = int(len(papers_list) * (1 - test_ratio))
            train = set(papers_list[:split])
            test = set(papers_list[split:])

            if not test:
                continue

            try:
                recommendations = recommender_fn(user_id, train)
                rec_list = [r[0] for r in recommendations]

                for k in ks:
                    all_metrics[f"precision@{k}"].append(
                        RecommenderEvaluator.precision_at_k(test, rec_list, k)
                    )
                    all_metrics[f"recall@{k}"].append(
                        RecommenderEvaluator.recall_at_k(test, rec_list, k)
                    )
                    all_metrics[f"ndcg@{k}"].append(
                        RecommenderEvaluator.ndcg_at_k(test, rec_list, k)
                    )
                all_metrics["map"].append(
                    RecommenderEvaluator.average_precision(test, rec_list)
                )
            except Exception as e:
                logger.warning(f"CV failed for user {user_id}: {e}")
                continue

        return {
            metric: float(np.mean(values)) if values else 0.0
            for metric, values in all_metrics.items()
        }
