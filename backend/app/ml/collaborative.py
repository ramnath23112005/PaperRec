import logging
from collections import defaultdict
from typing import Optional

import numpy as np
from scipy.sparse import csr_matrix
from sklearn.decomposition import TruncatedSVD

logger = logging.getLogger(__name__)


class CollaborativeRecommender:
    def __init__(self):
        self.user_item_matrix: Optional[np.ndarray] = None
        self.item_user_matrix: Optional[np.ndarray] = None
        self.user_map: dict[str, int] = {}
        self.reverse_user_map: dict[int, str] = {}
        self.item_map: dict[str, int] = {}
        self.reverse_item_map: dict[int, str] = {}
        self.user_factors: Optional[np.ndarray] = None
        self.item_factors: Optional[np.ndarray] = None
        self.n_factors = 50
        self._fitted = False

    def _build_matrices(self, interactions: list[dict]) -> tuple[csr_matrix, csr_matrix]:
        user_ids = set()
        item_ids = set()
        for row in interactions:
            user_ids.add(row["user_id"])
            item_ids.add(row["paper_id"])

        self.user_map = {uid: i for i, uid in enumerate(sorted(user_ids))}
        self.reverse_user_map = {i: uid for uid, i in self.user_map.items()}
        self.item_map = {iid: j for j, iid in enumerate(sorted(item_ids))}
        self.reverse_item_map = {j: iid for iid, j in self.item_map.items()}

        n_users = len(self.user_map)
        n_items = len(self.item_map)

        rows, cols, data = [], [], []
        for row in interactions:
            u = self.user_map[row["user_id"]]
            i = self.item_map[row["paper_id"]]
            weight = row.get("weight", 1.0)
            rows.append(u)
            cols.append(i)
            data.append(weight)

        user_item = csr_matrix(
            (data, (rows, cols)),
            shape=(n_users, n_items),
            dtype=np.float32,
        )
        item_user = csr_matrix(
            (data, (cols, rows)),
            shape=(n_items, n_users),
            dtype=np.float32,
        )

        return user_item, item_user

    def fit(self, interactions: list[dict]):
        if len(interactions) < 5:
            logger.warning("Too few interactions for collaborative filtering")
            return

        logger.info(f"Building collaborative filter with {len(interactions)} interactions")
        self.user_item_matrix, self.item_user_matrix = self._build_matrices(interactions)

        n_users, n_items = self.user_item_matrix.shape
        n_factors = min(self.n_factors, min(n_users, n_items) - 1)
        if n_factors < 2:
            logger.warning(f"Matrix too small ({n_users}x{n_items}) for SVD")
            self._fitted = False
            return

        try:
            svd = TruncatedSVD(n_components=n_factors, random_state=42)
            self.user_factors = svd.fit_transform(self.user_item_matrix)
            self.item_factors = svd.components_.T
            self._fitted = True
            logger.info(f"Collaborative model fitted: {n_users} users, {n_items} items, {n_factors} factors")
        except Exception as e:
            logger.error(f"SVD fitting failed: {e}")
            self._fitted = False

    def recommend_for_user(
        self,
        user_id: str,
        top_k: int = 20,
        exclude_ids: Optional[set[str]] = None,
    ) -> list[tuple[str, float]]:
        if not self._fitted:
            return []

        if user_id not in self.user_map:
            return []

        user_idx = self.user_map[user_id]
        user_vec = self.user_factors[user_idx].reshape(1, -1)
        scores = user_vec @ self.item_factors.T
        scores = scores.flatten()

        exclude_set = exclude_ids or set()
        exclude_indices = {self.item_map[iid] for iid in exclude_set if iid in self.item_map}

        scored_items = []
        for item_idx in range(len(self.reverse_item_map)):
            if item_idx in exclude_indices:
                continue
            scored_items.append((self.reverse_item_map[item_idx], float(scores[item_idx])))

        scored_items.sort(key=lambda x: x[1], reverse=True)
        return scored_items[:top_k]

    def recommend_by_user_similarity(
        self,
        user_id: str,
        top_k: int = 20,
        exclude_ids: Optional[set[str]] = None,
    ) -> list[tuple[str, float]]:
        if not self._fitted or user_id not in self.user_map:
            return []

        user_idx = self.user_map[user_id]
        user_vec = self.user_factors[user_idx]

        similarities = self.user_factors @ user_vec
        similar_users = np.argsort(similarities)[::-1][1:11]

        candidate_scores = defaultdict(float)
        for sim_user_idx in similar_users:
            sim_score = similarities[sim_user_idx]
            user_items = self.user_item_matrix[sim_user_idx].nonzero()[1]
            for item_idx in user_items:
                item_id = self.reverse_item_map[item_idx]
                if exclude_ids and item_id in exclude_ids:
                    continue
                candidate_scores[item_id] += sim_score * float(
                    self.user_item_matrix[sim_user_idx, item_idx]
                )

        scored = sorted(candidate_scores.items(), key=lambda x: x[1], reverse=True)
        return scored[:top_k]

    def get_similar_users(self, user_id: str, top_k: int = 10) -> list[tuple[str, float]]:
        if not self._fitted or user_id not in self.user_map:
            return []

        user_idx = self.user_map[user_id]
        user_vec = self.user_factors[user_idx]
        similarities = self.user_factors @ user_vec
        similar_indices = np.argsort(similarities)[::-1][1 : top_k + 1]
        return [
            (self.reverse_user_map[int(idx)], float(similarities[idx]))
            for idx in similar_indices
        ]
