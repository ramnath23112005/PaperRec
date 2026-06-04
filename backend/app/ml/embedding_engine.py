import os
import pickle
import logging
from typing import Optional

import faiss
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sentence_transformers import SentenceTransformer

from app.config import settings

logger = logging.getLogger(__name__)


class EmbeddingEngine:
    def __init__(self):
        self.bert_model: Optional[SentenceTransformer] = None
        self.tfidf_vectorizer: Optional[TfidfVectorizer] = None
        self.faiss_index: Optional[faiss.Index] = None
        self.id_map: dict[int, str] = {}
        self.reverse_id_map: dict[str, int] = {}
        self.dimension = settings.EMBEDDING_DIM
        self._load_or_init()

    def _load_or_init(self):
        os.makedirs(os.path.dirname(settings.FAISS_INDEX_PATH), exist_ok=True)

        if os.path.exists(settings.FAISS_INDEX_PATH):
            try:
                self.faiss_index = faiss.read_index(settings.FAISS_INDEX_PATH)
                with open(settings.FAISS_ID_MAP_PATH, "rb") as f:
                    mappings = pickle.load(f)
                    self.id_map = mappings["id_map"]
                    self.reverse_id_map = mappings["reverse_id_map"]
                logger.info(f"Loaded FAISS index with {self.faiss_index.ntotal} vectors")
            except Exception as e:
                logger.warning(f"Failed to load FAISS index: {e}. Reinitializing.")
                self._init_faiss()
        else:
            self._init_faiss()

    def _init_faiss(self):
        self.faiss_index = faiss.IndexFlatIP(self.dimension)
        self.id_map = {}
        self.reverse_id_map = {}

    def load_bert_model(self):
        if self.bert_model is None:
            logger.info(f"Loading BERT model: {settings.EMBEDDING_MODEL}")
            self.bert_model = SentenceTransformer(settings.EMBEDDING_MODEL)
        return self.bert_model

    def load_tfidf(self, texts: Optional[list[str]] = None):
        if self.tfidf_vectorizer is None:
            if texts:
                self.tfidf_vectorizer = TfidfVectorizer(
                    max_features=5000,
                    stop_words="english",
                    ngram_range=(1, 2),
                    sublinear_tf=True,
                )
                self.tfidf_vectorizer.fit(texts)
            else:
                self.tfidf_vectorizer = TfidfVectorizer(
                    max_features=5000,
                    stop_words="english",
                    ngram_range=(1, 2),
                    sublinear_tf=True,
                )
        return self.tfidf_vectorizer

    def encode_bert(self, texts: list[str]) -> np.ndarray:
        model = self.load_bert_model()
        embeddings = model.encode(texts, show_progress_bar=False, normalize_embeddings=True)
        return embeddings.astype(np.float32)

    def encode_tfidf(self, texts: list[str]) -> np.ndarray:
        vec = self.load_tfidf(texts)
        embeddings = vec.transform(texts).toarray().astype(np.float32)
        norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
        norms[norms == 0] = 1
        return embeddings / norms

    def add_to_index(self, paper_ids: list[str], embeddings: np.ndarray):
        start = self.faiss_index.ntotal
        self.faiss_index.add(embeddings)
        for i, pid in enumerate(paper_ids):
            fid = start + i
            self.id_map[fid] = pid
            self.reverse_id_map[pid] = fid
        self._save_index()

    def remove_from_index(self, paper_ids: list[str]):
        ids_to_remove = [self.reverse_id_map[pid] for pid in paper_ids if pid in self.reverse_id_map]
        if not ids_to_remove:
            return
        ids_to_remove_set = set(ids_to_remove)
        surviving_ids = [fid for fid in self.id_map if fid not in ids_to_remove_set]

        if not surviving_ids:
            self._init_faiss()
            self._save_index()
            return

        embeddings = []
        new_id_map = {}
        new_reverse_map = {}
        for new_fid, old_fid in enumerate(surviving_ids):
            pid = self.id_map[old_fid]
            vec = self.faiss_index.reconstruct(int(old_fid))
            embeddings.append(vec)
            new_id_map[new_fid] = pid
            new_reverse_map[pid] = new_fid

        self.faiss_index = faiss.IndexFlatIP(self.dimension)
        if embeddings:
            self.faiss_index.add(np.array(embeddings).astype(np.float32))
        self.id_map = new_id_map
        self.reverse_id_map = new_reverse_map
        self._save_index()

    def search(self, query_embedding: np.ndarray, top_k: int = 20) -> list[tuple[str, float]]:
        if self.faiss_index.ntotal == 0:
            return []
        distances, indices = self.faiss_index.search(query_embedding.reshape(1, -1), min(top_k, self.faiss_index.ntotal))
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx == -1:
                continue
            pid = self.id_map.get(int(idx))
            if pid:
                results.append((pid, float(dist)))
        return results

    def batch_search(self, query_embeddings: np.ndarray, top_k: int = 20) -> list[list[tuple[str, float]]]:
        if self.faiss_index.ntotal == 0:
            return [[] for _ in range(len(query_embeddings))]
        distances, indices = self.faiss_index.search(query_embeddings, min(top_k, self.faiss_index.ntotal))
        results = []
        for dist_row, idx_row in zip(distances, indices):
            row = []
            for dist, idx in zip(dist_row, idx_row):
                if idx == -1:
                    continue
                pid = self.id_map.get(int(idx))
                if pid:
                    row.append((pid, float(dist)))
            results.append(row)
        return results

    def get_embedding_by_id(self, paper_id: str) -> Optional[np.ndarray]:
        fid = self.reverse_id_map.get(paper_id)
        if fid is None:
            return None
        return self.faiss_index.reconstruct(int(fid))

    def compute_similarity(self, emb1: np.ndarray, emb2: np.ndarray) -> float:
        return float(np.dot(emb1, emb2))

    def _save_index(self):
        faiss.write_index(self.faiss_index, settings.FAISS_INDEX_PATH)
        with open(settings.FAISS_ID_MAP_PATH, "wb") as f:
            pickle.dump({
                "id_map": self.id_map,
                "reverse_id_map": self.reverse_id_map,
            }, f)

    @property
    def size(self) -> int:
        return self.faiss_index.ntotal if self.faiss_index else 0
