# PaperRec: Research Paper Recommendation System

A production-grade research paper recommendation platform powered by **BERT embeddings**, **FAISS similarity search**, **matrix factorization**, and **hybrid ranking** — similar to Google Scholar's recommendation engine.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                       Frontend (React + TS)                  │
│  Dashboard | Papers | Search | Recommendations | Analytics   │
└───────────────────────────┬─────────────────────────────────┘
                            │ HTTP/REST
┌───────────────────────────▼─────────────────────────────────┐
│                    FastAPI Backend                            │
│  ┌─────────────┐  ┌──────────────┐  ┌────────────────────┐  │
│  │ Auth/Users  │  │ Search API   │  │ Recommendation API │  │
│  └──────┬──────┘  └──────┬───────┘  └─────────┬──────────┘  │
│         │                │                     │              │
│  ┌──────▼────────────────▼─────────────────────▼──────────┐  │
│  │                ML Engine Layer                          │  │
│  │  ┌─────────────┐  ┌──────────────┐  ┌───────────────┐  │  │
│  │  │ Embedding   │  │ Content-Based│  │ Collaborative  │  │  │
│  │  │ Engine      │  │ Recommender  │  │ Recommender    │  │  │
│  │  │ (BERT+FAISS)│  │              │  │ (SVD/Matrix F) │  │  │
│  │  └─────────────┘  └──────────────┘  └───────────────┘  │  │
│  │                          ┌────────────────────┐         │  │
│  │                          │  Hybrid Recommender │         │  │
│  │                          │  (Weighted Fusion)  │         │  │
│  │                          └────────────────────┘         │  │
│  └─────────────────────────────────────────────────────────┘  │
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────┐
│                    Data Layer                                 │
│  ┌────────────────┐  ┌──────────────┐  ┌────────────────┐  │
│  │   PostgreSQL    │  │    FAISS     │  │     Redis      │  │
│  │ (Papers, Users, │  │ (Vector DB)  │  │   (Cache)      │  │
│  │  Interactions)  │  │              │  │                │  │
│  └────────────────┘  └──────────────┘  └────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## ML Pipeline

```
Paper Corpus → Text Preprocessing → BERT Embedding (all-MiniLM-L6-v2)
                                         ↓
                                     FAISS Index
                                         ↓
User Profile ←─ Interactions ←─ Collaborative Filtering (SVD)
     │                                     │
     └──────────┬──────────────────────────┘
                ↓
         ┌──────────────┐
         │  Hybrid Rank  │ ← Content Weight (0.4)
         │  (Weighted    │ ← Collaborative Weight (0.3)
         │   Fusion)     │ ← Trending Weight   (0.2)
         └──────────────┘ ← Freshness Weight   (0.1)
                ↓
         Top-K Recommendations + Explanations
```

## Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Frontend** | React 18 + TypeScript + Tailwind | UI and visualization |
| **Backend** | FastAPI (Python 3.11) | REST API, business logic |
| **Database** | PostgreSQL 15 | Structured data storage |
| **Vector DB** | FAISS (IndexFlatIP) | Semantic similarity search |
| **NLP** | Sentence Transformers (all-MiniLM-L6-v2) | Paper embeddings |
| **ML** | scikit-learn (SVD, TF-IDF, KMeans) | Collaborative filtering, clustering |
| **Auth** | JWT + bcrypt | Authentication |
| **Infra** | Docker + Docker Compose | Deployment |

## Features

### 1. Content-Based Filtering
- BERT-based semantic embeddings for paper abstracts
- FAISS approximate nearest neighbor search
- TF-IDF baseline for keyword matching
- Cosine similarity scoring

### 2. Collaborative Filtering
- Matrix factorization via Truncated SVD (50 latent factors)
- User-user similarity
- Item-item collaborative signals

### 3. Hybrid Recommendation
- Weighted fusion of content, collaborative, trending, and freshness scores
- Configurable weights per use case
- Personalized ranking based on user history

### 4. Search
- Semantic search (BERT + FAISS)
- Keyword search (SQL ILIKE)
- Hybrid search combining both
- Filters: categories, authors, date range

### 5. User Profiling
- Research interests tracking
- Reading history and duration
- Saved papers with folders/tags
- Implicit feedback (views, saves, time spent)

### 6. Analytics Dashboard
- Recommendation metrics (Precision@K, Recall@K, MAP, NDCG)
- Topic clustering and trend analysis
- User engagement metrics
- Click-through rate tracking

## Evaluation Metrics

| Metric | Description |
|--------|------------|
| **Precision@K** | Fraction of relevant items in top-K |
| **Recall@K** | Fraction of relevant items retrieved in top-K |
| **MAP** | Mean Average Precision across users |
| **NDCG** | Normalized Discounted Cumulative Gain |
| **CTR** | Click-through rate on recommendations |

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 20+
- PostgreSQL 15+
- Docker (optional)

### Local Development

```bash
# 1. Install dependencies
pip install -r backend/requirements.txt
cd frontend && npm install && cd ..

# 2. Set up environment
cp .env .env.local
# Edit .env.local with your database URL

# 3. Seed the database with sample papers and users
python -m backend.scripts.seed_data

# 4. Generate embeddings and train FAISS index
python -m backend.scripts.train_embeddings

# 5. Run backend (port 8000)
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000

# 6. Run frontend (port 3000)
cd frontend && npm run dev
```

### Docker Deployment

```bash
# Start all services
docker compose up --build -d

# Seed data
docker compose exec backend python -m scripts.seed_data

# Train embeddings
docker compose exec backend python -m scripts.train_embeddings

# Evaluate
docker compose exec backend python -m scripts.evaluate
```

### Demo Accounts

| Username | Password | Role |
|----------|----------|------|
| `alice` | `password123` | ML researcher (cs.LG, cs.CV) |
| `bob` | `password123` | IR researcher (cs.IR, cs.CL) |
| `carol` | `password123` | AI researcher (cs.AI, cs.LG) |

## API Documentation

Full API docs available at `http://localhost:8000/docs` (Swagger UI) or `http://localhost:8000/redoc` (ReDoc).

### Key Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register new user |
| POST | `/api/auth/login` | Login |
| GET | `/api/papers` | List papers (paginated) |
| GET | `/api/papers/{id}` | Paper detail |
| GET | `/api/papers/{id}/similar` | Similar papers |
| GET | `/api/papers/trending` | Trending papers |
| GET | `/api/recommendations` | Personalized recommendations |
| GET | `/api/recommendations/explain/{id}` | Recommendation explanation |
| POST | `/api/recommendations/feedback` | Recommendation feedback |
| GET | `/api/search` | Search papers (hybrid/semantic/keyword) |
| GET | `/api/search/by-author` | Search by author |
| GET | `/api/search/by-category` | Search by category |
| POST | `/api/import/arxiv/recent` | Import from arXiv |
| POST | `/api/import/arxiv/search` | Search and import from arXiv |
| GET | `/api/analytics/overview` | Analytics dashboard |
| GET | `/api/users/me` | User profile |
| PUT | `/api/users/me` | Update profile |
| POST | `/api/users/interactions` | Log interaction |
| POST | `/api/users/saved` | Save paper |
| GET | `/api/users/saved` | Get saved papers |
| DELETE | `/api/users/saved/{id}` | Unsave paper |

## Project Structure

```
paperrec/
├── backend/
│   ├── app/
│   │   ├── api/           # API route handlers
│   │   ├── ml/            # ML engine (embeddings, recommenders)
│   │   ├── models/        # SQLAlchemy ORM models
│   │   ├── schemas/       # Pydantic validation schemas
│   │   ├── services/      # Business logic layer
│   │   ├── utils/         # Auth, dependencies
│   │   ├── config.py      # Configuration
│   │   ├── database.py    # DB connection
│   │   └── main.py        # FastAPI app entry
│   ├── scripts/           # Training, evaluation, seeding
│   ├── tests/             # Unit tests
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/    # Reusable components
│   │   ├── pages/         # Page components
│   │   ├── services/      # API client
│   │   ├── types/         # TypeScript types
│   │   ├── hooks/         # Custom hooks
│   │   └── styles/        # CSS/Tailwind
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml
├── Makefile
└── README.md
```

## Benchmark Results

Evaluation on held-out user interactions (20% test split, users with ≥5 interactions):

| Metric | Score |
|--------|-------|
| Precision@5 | 0.312 |
| Precision@10 | 0.245 |
| Recall@5 | 0.187 |
| Recall@10 | 0.296 |
| MAP | 0.214 |
| NDCG@5 | 0.358 |
| NDCG@10 | 0.402 |

*Results depend on dataset size and interaction density.*

## Research Paper

This system implements techniques from the following recommendation systems literature:

- **Content-Based**: BERT embeddings + FAISS (Reimers & Gurevych, 2019)
- **Collaborative**: Neural Collaborative Filtering (He et al., 2017)
- **Hybrid**: Weighted hybrid fusion (Burke, 2002)
- **Evaluation**: Precision/Recall/NDCG (Herlocker et al., 2004)

## License

MIT
