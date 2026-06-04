import logging
from collections import Counter, defaultdict
from typing import Optional

import numpy as np
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA

from app.ml.embedding_engine import EmbeddingEngine

logger = logging.getLogger(__name__)


class TopicModeler:
    def __init__(self, embedding_engine: EmbeddingEngine):
        self.embedding_engine = embedding_engine
        self.cluster_model: Optional[KMeans] = None
        self.n_clusters = 20
        self.cluster_labels: dict[str, int] = {}
        self.cluster_topics: dict[int, list[str]] = {}

    def fit_clusters(self, paper_ids: list[str], paper_texts: list[str]):
        if len(paper_ids) < self.n_clusters:
            logger.warning("Too few papers for clustering")
            return

        logger.info(f"Fitting topic clusters on {len(paper_ids)} papers")
        embeddings = self.embedding_engine.encode_bert(paper_texts)
        n_clusters = min(self.n_clusters, len(paper_ids) // 2)

        self.cluster_model = KMeans(
            n_clusters=n_clusters, random_state=42, n_init=10
        )
        labels = self.cluster_model.fit_predict(embeddings)

        for pid, label in zip(paper_ids, labels):
            self.cluster_labels[pid] = int(label)

        cluster_texts = defaultdict(list)
        for text, label in zip(paper_texts, labels):
            cluster_texts[int(label)].append(text)

        for cluster_id, texts in cluster_texts.items():
            words = self._extract_cluster_keywords(texts)
            self.cluster_topics[cluster_id] = words[:10]

        logger.info(f"Created {n_clusters} topic clusters")

    def get_cluster_for_paper(self, paper_id: str) -> Optional[int]:
        return self.cluster_labels.get(paper_id)

    def get_similar_papers_by_cluster(
        self,
        paper_id: str,
        all_paper_ids: list[str],
        top_k: int = 20,
    ) -> list[str]:
        cluster = self.cluster_labels.get(paper_id)
        if cluster is None:
            return []

        same_cluster = [
            pid for pid in all_paper_ids
            if self.cluster_labels.get(pid) == cluster and pid != paper_id
        ]
        return same_cluster[:top_k]

    def get_topic_trends(
        self,
        paper_ids: list[str],
        categories: list[str],
        citations: list[int],
        dates: list,
    ) -> list[dict]:
        topic_data = defaultdict(lambda: {
            "paper_count": 0,
            "total_citations": 0,
            "recent_count": 0,
            "papers": [],
        })

        for pid, cat, cit, date in zip(paper_ids, categories, citations, dates):
            topic_data[cat]["paper_count"] += 1
            topic_data[cat]["total_citations"] += cit
            topic_data[cat]["papers"].append(pid)

        trends = []
        for topic, data in topic_data.items():
            avg_cit = data["total_citations"] / max(data["paper_count"], 1)
            trends.append({
                "topic": topic,
                "paper_count": data["paper_count"],
                "avg_citations": avg_cit,
                "growth_rate": 0.0,
                "trend_score": avg_cit * np.log1p(data["paper_count"]),
            })

        trends.sort(key=lambda x: x["trend_score"], reverse=True)
        return trends

    def _extract_cluster_keywords(self, texts: list[str], n_keywords: int = 10) -> list[str]:
        from sklearn.feature_extraction.text import TfidfVectorizer

        if len(texts) < 2:
            return []

        vec = TfidfVectorizer(
            max_features=1000,
            stop_words="english",
            max_df=0.8,
            min_df=1,
        )
        try:
            tfidf = vec.fit_transform(texts)
            avg_tfidf = np.array(tfidf.mean(axis=0)).flatten()
            top_indices = np.argsort(avg_tfidf)[::-1][:n_keywords]
            return [vec.get_feature_names_out()[i] for i in top_indices]
        except Exception:
            return []

    def reduce_dimensions(self, paper_ids: list[str], n_components: int = 2) -> dict:
        embeddings = []
        valid_ids = []
        for pid in paper_ids:
            emb = self.embedding_engine.get_embedding_by_id(pid)
            if emb is not None:
                embeddings.append(emb)
                valid_ids.append(pid)

        if len(embeddings) < 2:
            return {}

        pca = PCA(n_components=min(n_components, len(embeddings) - 1))
        reduced = pca.fit_transform(np.array(embeddings))

        clusters = {}
        for pid, coord in zip(valid_ids, reduced):
            clusters[pid] = {
                "x": float(coord[0]),
                "y": float(coord[1]) if n_components > 1 else 0.0,
                "cluster": self.cluster_labels.get(pid, -1),
            }
        return clusters
