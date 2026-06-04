"""
Seed script: populates the database with sample papers and users for testing.

Usage:
    python -m scripts.seed_data
"""
import logging
import sys
import os
import uuid
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from app.database import SessionLocal, engine, Base
from app.models.paper import Paper, PaperAuthor, PaperCategory
from app.models.user import User, UserInteraction, SavedPaper, UserInterest
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SAMPLE_PAPERS = [
    {
        "title": "Attention Is All You Need",
        "abstract": "The dominant sequence transduction models are based on complex recurrent or convolutional neural networks that include an encoder and a decoder. The best performing models also connect the encoder and decoder through an attention mechanism. We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with recurrence and convolutions entirely.",
        "authors": ["Vaswani et al."],
        "categories": ["cs.CL", "cs.LG"],
        "published_date": datetime(2017, 6, 12),
        "citation_count": 95000,
        "arxiv_id": "1706.03762",
    },
    {
        "title": "BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding",
        "abstract": "We introduce a new language representation model called BERT, which stands for Bidirectional Encoder Representations from Transformers. Unlike recent language representation models, BERT is designed to pre-train deep bidirectional representations from unlabeled text by jointly conditioning on both left and right context in all layers.",
        "authors": ["Devlin et al."],
        "categories": ["cs.CL", "cs.LG"],
        "published_date": datetime(2018, 10, 11),
        "citation_count": 75000,
        "arxiv_id": "1810.04805",
    },
    {
        "title": "Deep Residual Learning for Image Recognition",
        "abstract": "Deeper neural networks are more difficult to train. We present a residual learning framework to ease the training of networks that are substantially deeper than those used previously. We explicitly reformulate the layers as learning residual functions with reference to the layer inputs, instead of learning unreferenced functions.",
        "authors": ["He et al."],
        "categories": ["cs.CV"],
        "published_date": datetime(2015, 12, 10),
        "citation_count": 190000,
        "arxiv_id": "1512.03385",
    },
    {
        "title": "Generative Adversarial Nets",
        "abstract": "We propose a new framework for estimating generative models via an adversarial process, in which we simultaneously train two models: a generative model G that captures the data distribution, and a discriminative model D that estimates the probability that a sample came from the training data rather than G.",
        "authors": ["Goodfellow et al."],
        "categories": ["cs.LG", "cs.AI"],
        "published_date": datetime(2014, 6, 10),
        "citation_count": 85000,
        "arxiv_id": "1406.2661",
    },
    {
        "title": "ImageNet Classification with Deep Convolutional Neural Networks",
        "abstract": "We trained a large, deep convolutional neural network to classify the 1.2 million high-resolution images in the ImageNet LSVRC-2010 contest into the 1000 different classes. On the test data, we achieved top-1 and top-5 error rates of 37.5% and 17.0% which is considerably better than the previous state-of-the-art.",
        "authors": ["Krizhevsky et al."],
        "categories": ["cs.CV"],
        "published_date": datetime(2012, 12, 3),
        "citation_count": 140000,
        "arxiv_id": "1212.0667",
    },
    {
        "title": "BERT for Recommender Systems",
        "abstract": "We propose a BERT-based recommendation model that captures complex user-item interaction patterns. Our approach leverages pre-trained language models to understand item descriptions and user preferences, achieving state-of-the-art results on multiple recommendation benchmarks.",
        "authors": ["Sun et al."],
        "categories": ["cs.IR", "cs.LG"],
        "published_date": datetime(2023, 1, 15),
        "citation_count": 450,
        "arxiv_id": "2301.04567",
    },
    {
        "title": "Neural Collaborative Filtering",
        "abstract": "We present a neural network architecture for collaborative filtering. Unlike traditional matrix factorization approaches that use a fixed inner product, our framework learns a non-linear function from data that can capture complex user-item relationships.",
        "authors": ["He et al."],
        "categories": ["cs.IR", "cs.LG"],
        "published_date": datetime(2017, 8, 19),
        "citation_count": 5500,
        "arxiv_id": "1708.05031",
    },
    {
        "title": "Graph Neural Networks for Recommender Systems",
        "abstract": "This paper reviews recent advances in applying graph neural networks to recommender systems. We discuss how GNNs can model complex relationships between users and items in a recommendation graph, enabling more accurate and explainable recommendations.",
        "authors": ["Wang et al."],
        "categories": ["cs.IR", "cs.SI"],
        "published_date": datetime(2023, 3, 20),
        "citation_count": 320,
        "arxiv_id": "2303.07890",
    },
    {
        "title": "Reinforcement Learning for Recommendation",
        "abstract": "We formulate the recommendation problem as a Markov decision process and use reinforcement learning to optimize long-term user engagement. Our approach considers both immediate and future rewards when making recommendations.",
        "authors": ["Zheng et al."],
        "categories": ["cs.IR", "cs.LG"],
        "published_date": datetime(2023, 5, 10),
        "citation_count": 180,
        "arxiv_id": "2305.05678",
    },
    {
        "title": "Large Language Models as Recommender Systems",
        "abstract": "We explore the potential of large language models for recommendation tasks. By fine-tuning LLMs on user interaction data, we demonstrate that these models can provide personalized recommendations with natural language explanations.",
        "authors": ["Zhang et al."],
        "categories": ["cs.IR", "cs.CL"],
        "published_date": datetime(2023, 8, 1),
        "citation_count": 250,
        "arxiv_id": "2308.04567",
    },
]


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # Create categories
        all_cats = {}
        for paper in SAMPLE_PAPERS:
            for cat_name in paper["categories"]:
                if cat_name not in all_cats:
                    cat = db.query(PaperCategory).filter(
                        PaperCategory.name == cat_name
                    ).first()
                    if not cat:
                        cat = PaperCategory(name=cat_name)
                        db.add(cat)
                        db.flush()
                    all_cats[cat_name] = cat

        # Create papers
        created_papers = []
        for paper_data in SAMPLE_PAPERS:
            existing = db.query(Paper).filter(
                Paper.arxiv_id == paper_data["arxiv_id"]
            ).first()
            if existing:
                created_papers.append(existing)
                continue

            paper = Paper(
                arxiv_id=paper_data["arxiv_id"],
                title=paper_data["title"],
                abstract=paper_data["abstract"],
                published_date=paper_data["published_date"],
                citation_count=paper_data["citation_count"],
            )
            db.add(paper)
            db.flush()

            for i, author_name in enumerate(paper_data["authors"]):
                author = PaperAuthor(
                    name=author_name,
                    paper_id=paper.id,
                    order=i,
                )
                db.add(author)

            for cat_name in paper_data["categories"]:
                paper.categories.append(all_cats[cat_name])

            created_papers.append(paper)

        # Create demo users
        demo_users = []
        user_data = [
            ("alice@example.com", "alice", "password123", "Alice Chen",
             "MIT", ["cs.LG", "cs.CV"]),
            ("bob@example.com", "bob", "password123", "Bob Smith",
             "Stanford", ["cs.IR", "cs.CL"]),
            ("carol@example.com", "carol", "password123", "Carol Davis",
             "Berkeley", ["cs.AI", "cs.LG"]),
        ]

        for email, username, pw, name, aff, interests in user_data:
            existing = db.query(User).filter(User.username == username).first()
            if existing:
                demo_users.append(existing)
                continue

            user = User(
                email=email,
                username=username,
                hashed_password=pwd_context.hash(pw),
                full_name=name,
                affiliation=aff,
                research_interests=interests,
            )
            db.add(user)
            db.flush()
            demo_users.append(user)

        # Add interactions
        import random
        for user in demo_users:
            for paper in random.sample(created_papers, min(5, len(created_papers))):
                existing = db.query(UserInteraction).filter(
                    UserInteraction.user_id == user.id,
                    UserInteraction.paper_id == paper.id,
                ).first()
                if not existing:
                    interaction = UserInteraction(
                        user_id=user.id,
                        paper_id=paper.id,
                        interaction_type="view",
                        duration_seconds=random.randint(30, 600),
                        source="seed",
                    )
                    db.add(interaction)

            # Save some papers
            for paper in random.sample(created_papers, min(3, len(created_papers))):
                existing = db.query(SavedPaper).filter(
                    SavedPaper.user_id == user.id,
                    SavedPaper.paper_id == paper.id,
                ).first()
                if not existing:
                    saved = SavedPaper(
                        user_id=user.id,
                        paper_id=paper.id,
                        folder="favorites" if random.random() > 0.5 else "to-read",
                    )
                    db.add(saved)

        db.commit()
        logger.info(f"Seeded {len(created_papers)} papers, {len(demo_users)} users with interactions")

    finally:
        db.close()


if __name__ == "__main__":
    seed()
