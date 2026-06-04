import logging
from typing import Optional

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from app.ml.embedding_engine import EmbeddingEngine

logger = logging.getLogger(__name__)


class ContentBasedRecommender:
    def __init__(self, embedding_engine: EmbeddingEngine):
        self.embedding_engine = embedding_engine

    def recommend_by_paper(
        self,
        paper_id: str,
        top_k: int = 20,
        exclude_ids: Optional[set[str]] = None,
    ) -> list[tuple[str, float]]:
        query_emb = self.embedding_engine.get_embedding_by_id(paper_id)
        if query_emb is None:
            logger.warning(f"Paper {paper_id} not found in FAISS index")
            return []

        results = self.embedding_engine.search(query_emb, top_k=top_k + len(exclude_ids or []))
        filtered = [(pid, score) for pid, score in results if pid != paper_id]
        if exclude_ids:
            filtered = [(pid, score) for pid, score in filtered if pid not in exclude_ids]
        return filtered[:top_k]

    def recommend_by_text(
        self,
        text: str,
        top_k: int = 20,
        exclude_ids: Optional[set[str]] = None,
    ) -> list[tuple[str, float]]:
        query_emb = self.embedding_engine.encode_bert([text])[0]
        results = self.embedding_engine.search(query_emb, top_k=top_k + len(exclude_ids or []))
        if exclude_ids:
            results = [(pid, score) for pid, score in results if pid not in exclude_ids]
        return results[:top_k]

    def recommend_by_interests(
        self,
        interests: list[str],
        top_k: int = 20,
        exclude_ids: Optional[set[str]] = None,
    ) -> list[tuple[str, float]]:
        if not interests:
            return []

        interest_text = " ".join(interests)
        query_emb = self.embedding_engine.encode_bert([interest_text])[0]

        exclude_set = exclude_ids or set()
        results = self.embedding_engine.search(
            query_emb, top_k=top_k + len(exclude_set)
        )
        results = [(pid, score) for pid, score in results if pid not in exclude_set]
        return results[:top_k]

    def recommend_by_history(
        self,
        interacted_paper_ids: list[str],
        interaction_weights: Optional[list[float]] = None,
        top_k: int = 20,
    ) -> list[tuple[str, float]]:
        if not interacted_paper_ids:
            return []

        if interaction_weights is None:
            interaction_weights = [1.0] * len(interacted_paper_ids)

        embeddings = []
        weights = []
        for pid, w in zip(interacted_paper_ids, interaction_weights):
            emb = self.embedding_engine.get_embedding_by_id(pid)
            if emb is not None:
                embeddings.append(emb * w)
                weights.append(w)

        if not embeddings:
            return []

        user_profile = np.mean(embeddings, axis=0)
        user_profile = user_profile / (np.linalg.norm(user_profile) + 1e-8)

        exclude_set = set(interacted_paper_ids)
        results = self.embedding_engine.search(
            user_profile, top_k=top_k + len(exclude_set)
        )
        results = [(pid, score) for pid, score in results if pid not in exclude_set]
        return results[:top_k]

    def get_explanation(
        self,
        target_paper_id: str,
        source_paper_id: str,
    ) -> dict:
        target_emb = self.embedding_engine.get_embedding_by_id(target_paper_id)
        source_emb = self.embedding_engine.get_embedding_by_id(source_paper_id)

        if target_emb is None or source_emb is None:
            return {
                "explanation_type": "content_based",
                "similarity_score": 0.0,
                "contribution_description": "Embedding not available",
            }

        sim = self.embedding_engine.compute_similarity(target_emb, source_emb)
        return {
            "explanation_type": "content_based",
            "similar_paper_id": source_paper_id,
            "similarity_score": sim,
            "contribution_description": (
                f"This paper has semantically similar content "
                f"(cosine similarity: {sim:.3f}) to a paper you interacted with."
            ),
        }
