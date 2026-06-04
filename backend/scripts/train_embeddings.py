"""
Training script: generates BERT embeddings for all papers and stores them in FAISS.

Usage:
    python -m scripts.train_embeddings
"""
import logging
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from app.database import SessionLocal
from app.models.paper import Paper
from app.ml.embedding_engine import EmbeddingEngine
from tqdm import tqdm


def train():
    db = SessionLocal()
    try:
        total = db.query(Paper).count()
        logger.info(f"Found {total} papers to embed")

        engine = EmbeddingEngine()
        batch_size = 64

        for offset in tqdm(range(0, total, batch_size), desc="Embedding papers"):
            papers = (
                db.query(Paper)
                .offset(offset)
                .limit(batch_size)
                .all()
            )
            if not papers:
                break

            texts = [f"{p.title} {p.abstract}" for p in papers]
            ids = [str(p.id) for p in papers]

            embeddings = engine.encode_bert(texts)
            engine.add_to_index(ids, embeddings)

            for p, emb in zip(papers, embeddings):
                p.embedding_raw = emb.tolist()

            db.commit()

        logger.info(f"Training complete. FAISS index has {engine.size} vectors")

    finally:
        db.close()


if __name__ == "__main__":
    train()
