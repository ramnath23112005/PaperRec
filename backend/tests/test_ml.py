"""Tests for the ML engine components."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import numpy as np
import pytest
from unittest.mock import Mock, patch

from app.ml.evaluation import RecommenderEvaluator
from app.ml.embedding_engine import EmbeddingEngine


class TestEvaluator:
    def test_precision_at_k_basic(self):
        relevant = {"a", "b", "c"}
        recommended = ["a", "b", "d", "e", "f"]
        assert RecommenderEvaluator.precision_at_k(relevant, recommended, 3) == 2 / 3

    def test_precision_at_k_empty(self):
        assert RecommenderEvaluator.precision_at_k(set(), [], 5) == 0.0

    def test_recall_at_k_basic(self):
        relevant = {"a", "b", "c"}
        recommended = ["a", "b", "d"]
        assert RecommenderEvaluator.recall_at_k(relevant, recommended, 3) == 2 / 3

    def test_recall_at_k_perfect(self):
        relevant = {"a", "b"}
        recommended = ["a", "b"]
        assert RecommenderEvaluator.recall_at_k(relevant, recommended, 2) == 1.0

    def test_average_precision(self):
        relevant = {"a", "b"}
        recommended = ["a", "c", "b", "d"]
        ap = RecommenderEvaluator.average_precision(relevant, recommended)
        expected = (1.0 + (2 / 3)) / 2
        assert ap == expected

    def test_ndcg_at_k(self):
        relevant = {"a", "b"}
        recommended = ["a", "c", "b", "d"]
        ndcg = RecommenderEvaluator.ndcg_at_k(relevant, recommended, 4)
        assert 0 < ndcg <= 1.0

    def test_ndcg_perfect(self):
        relevant = {"a", "b"}
        recommended = ["a", "b"]
        assert RecommenderEvaluator.ndcg_at_k(relevant, recommended, 2) == 1.0

    def test_map(self):
        q_rel = [{"a", "b"}, {"c"}]
        q_rec = [["a", "b", "d"], ["c", "e"]]
        map_score = RecommenderEvaluator.mean_average_precision(q_rel, q_rec)
        assert map_score > 0


class TestEmbeddingEngine:
    @pytest.fixture
    def engine(self, tmp_path):
        with patch("app.config.settings.FAISS_INDEX_PATH", str(tmp_path / "test_index.bin")):
            with patch("app.config.settings.FAISS_ID_MAP_PATH", str(tmp_path / "test_map.pkl")):
                eng = EmbeddingEngine()
                yield eng

    def test_init_creates_empty_index(self, engine):
        assert engine.size == 0

    def test_add_and_search(self, engine):
        paper_ids = ["p1", "p2"]
        embeddings = np.array([[1.0, 0.0], [0.0, 1.0]], dtype=np.float32)
        engine.add_to_index(paper_ids, embeddings)
        assert engine.size == 2

        results = engine.search(np.array([1.0, 0.0], dtype=np.float32), top_k=2)
        assert len(results) == 2
        assert results[0][0] == "p1"

    def test_search_empty_index(self, engine):
        results = engine.search(np.array([1.0, 0.0], dtype=np.float32))
        assert results == []

    def test_id_map(self, engine):
        engine.add_to_index(["p1"], np.array([[1.0, 0.0]], dtype=np.float32))
        assert engine.reverse_id_map["p1"] == 0
        assert engine.id_map[0] == "p1"

    def test_get_embedding_by_id(self, engine):
        emb = np.array([1.0, 0.0], dtype=np.float32)
        engine.add_to_index(["p1"], emb.reshape(1, -1))
        retrieved = engine.get_embedding_by_id("p1")
        assert retrieved is not None
        assert np.allclose(retrieved, emb)


class TestContentBasedRecommender:
    @pytest.fixture
    def engine(self, tmp_path):
        with patch("app.config.settings.FAISS_INDEX_PATH", str(tmp_path / "cb_index.bin")):
            with patch("app.config.settings.FAISS_ID_MAP_PATH", str(tmp_path / "cb_map.pkl")):
                eng = EmbeddingEngine()
                eng.add_to_index(["p1", "p2", "p3"], np.array([
                    [1.0, 0.0, 0.0],
                    [0.9, 0.1, 0.0],
                    [0.0, 1.0, 0.0],
                ], dtype=np.float32))
                yield eng

    def test_recommend_by_paper(self, engine):
        from app.ml.content_based import ContentBasedRecommender
        cb = ContentBasedRecommender(engine)
        recs = cb.recommend_by_paper("p1", top_k=5)
        assert len(recs) >= 2
        pids = [pid for pid, _ in recs]
        assert "p1" not in pids
        assert recs[0][0] == "p2"

    def test_recommend_by_paper_with_exclude(self, engine):
        from app.ml.content_based import ContentBasedRecommender
        cb = ContentBasedRecommender(engine)
        recs = cb.recommend_by_paper("p1", top_k=5, exclude_ids={"p2"})
        pids = [pid for pid, _ in recs]
        assert "p2" not in pids

    def test_get_explanation(self, engine):
        from app.ml.content_based import ContentBasedRecommender
        cb = ContentBasedRecommender(engine)
        exp = cb.get_explanation("p1", "p2")
        assert exp["explanation_type"] == "content_based"
        assert exp["similarity_score"] > 0
