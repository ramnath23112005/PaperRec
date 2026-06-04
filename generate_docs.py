"""
PaperRec — Research Paper Recommendation System
Documentation Generator (python-docx)

Usage:
    python generate_docs.py
"""
import os
from datetime import datetime

from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


doc = Document()

# ── Styles ────────────────────────────────────────────────────────────
style = doc.styles['Normal']
style.font.name = 'Calibri'
style.font.size = Pt(11)
style.paragraph_format.space_after = Pt(4)
style.paragraph_format.line_spacing = 1.15

for level in range(1, 4):
    hs = doc.styles[f'Heading {level}']
    hs.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)

code_style = doc.styles.add_style('Code', WD_STYLE_TYPE.PARAGRAPH)
code_style.font.name = 'Consolas'
code_style.font.size = Pt(9)
code_style.font.color.rgb = RGBColor(0x1A, 0x1A, 0x2E)
code_style.paragraph_format.space_before = Pt(2)
code_style.paragraph_format.space_after = Pt(2)


def set_cell_shading(cell, color_hex):
    """Set background color for a table cell."""
    shading = OxmlElement('w:shd')
    shading.set(qn('w:fill'), color_hex)
    shading.set(qn('w:val'), 'clear')
    cell._tc.get_or_add_tcPr().append(shading)


def add_table_row(table, cells_data, header=False):
    row = table.add_row()
    for i, text in enumerate(cells_data):
        cell = row.cells[i]
        cell.text = str(text)
        p = cell.paragraphs[0]
        if header:
            set_cell_shading(cell, '1E3A8A')
            for run in p.runs:
                run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                run.font.bold = True
                run.font.size = Pt(10)
        else:
            for run in p.runs:
                run.font.size = Pt(9.5)
    return row


# ═══════════════════════════════════════════════════════════════════════
#  TITLE PAGE
# ═══════════════════════════════════════════════════════════════════════
for _ in range(6):
    doc.add_paragraph()

tit = doc.add_paragraph()
tit.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = tit.add_run('PaperRec')
run.font.size = Pt(48)
run.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)
run.bold = True

sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = sub.add_run('Research Paper Recommendation System')
run.font.size = Pt(20)
run.font.color.rgb = RGBColor(0x4B, 0x55, 0x63)

doc.add_paragraph()

tag = doc.add_paragraph()
tag.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = tag.add_run('Content-Based Filtering  ·  Collaborative Filtering  ·  Hybrid Ranking')
run.font.size = Pt(12)
run.font.color.rgb = RGBColor(0x6B, 0x72, 0x80)

doc.add_paragraph()

meta = doc.add_paragraph()
meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
meta.add_run(f'Generated: {datetime.now().strftime("%B %d, %Y")}\n').font.size = Pt(11)
meta.add_run('Stack: React + TypeScript · FastAPI · PostgreSQL · FAISS · Sentence Transformers').font.size = Pt(11)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════
#  TABLE OF CONTENTS (manual)
# ═══════════════════════════════════════════════════════════════════════
doc.add_heading('Table of Contents', level=1)
toc_items = [
    '1. Project Overview',
    '2. System Architecture',
    '3. Technology Stack',
    '4. ML Pipeline & Recommendation Engine',
    '    4.1  Embedding Engine',
    '    4.2  Content-Based Recommender',
    '    4.3  Collaborative Recommender',
    '    4.4  Hybrid Recommender',
    '    4.5  Evaluation Metrics',
    '    4.6  Topic Modeler',
    '5. Database Schema',
    '6. API Reference',
    '    6.1  Authentication',
    '    6.2  Papers',
    '    6.3  Recommendations',
    '    6.4  Search',
    '    6.5  Users & Interactions',
    '    6.6  Analytics',
    '    6.7  Data Import',
    '7. Frontend Application',
    '8. Training & Evaluation Scripts',
    '9. Deployment (Docker)',
    '10. CI/CD Pipeline',
    '11. Quick-Start Guide',
]
for item in toc_items:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(1)
    run = p.add_run(item)
    if not item.startswith('    '):
        run.bold = True
        run.font.size = Pt(11)
    else:
        run.font.size = Pt(10)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════
#  1. PROJECT OVERVIEW
# ═══════════════════════════════════════════════════════════════════════
doc.add_heading('1. Project Overview', level=1)
doc.add_paragraph(
    'PaperRec is a production-grade research paper recommendation platform designed to help '
    'researchers discover relevant academic papers. The system combines multiple recommendation '
    'paradigms — content-based filtering, collaborative filtering, and hybrid ranking — to '
    'deliver personalized, explainable paper recommendations similar to Google Scholar\'s engine.'
)
doc.add_paragraph(
    'Papers are sourced from arXiv and enriched with BERT embeddings stored in a FAISS vector '
    'index for real-time semantic similarity search. The system builds user profiles from '
    'implicit and explicit feedback (views, saves, reading duration, ratings) and uses matrix '
    'factorization (Truncated SVD) for collaborative signals.'
)

doc.add_heading('Key Capabilities', level=2)
bullets = [
    'Semantic paper search using BERT + FAISS (sub-10ms queries)',
    'Personalized hybrid recommendations with configurable weight blending',
    'Content-based matching via abstract embedding similarity',
    'Collaborative filtering via matrix factorization (50 latent factors)',
    'Recommendation explainability — why each paper was suggested',
    'Analytics dashboard with Precision@K, Recall@K, NDCG, MAP, CTR',
    'arXiv integration for importing papers in real-time',
    'Topic clustering and research trend analysis',
    'JWT-authenticated REST API with auto-generated Swagger/ReDoc docs',
]
for b in bullets:
    doc.add_paragraph(b, style='List Bullet')

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════
#  2. SYSTEM ARCHITECTURE
# ═══════════════════════════════════════════════════════════════════════
doc.add_heading('2. System Architecture', level=1)
doc.add_paragraph(
    'The system follows a three-tier architecture: Presentation (React), Application (FastAPI), '
    'and Data (PostgreSQL + FAISS + Redis).'
)

tiers = [
    ('Presentation Layer', 'React 18 + TypeScript + Tailwind CSS. SPA with client-side routing, '
     'state management via React Context, Recharts for analytics visualizations. Communicates '
     'with the backend via REST.'),
    ('Application Layer', 'FastAPI (Python 3.11) provides the REST API. Business logic is '
     'encapsulated in Service classes. The ML Engine layer contains all recommendation logic, '
     'embedding generation, and evaluation routines.'),
    ('Data Layer', 'PostgreSQL stores structured data (papers, users, interactions). FAISS '
     'IndexFlatIP serves as the vector database for BERT embeddings. Redis provides optional '
     'caching layer.'),
]
for title, desc in tiers:
    p = doc.add_paragraph()
    run = p.add_run(f'{title}: ')
    run.bold = True
    p.add_run(desc)

doc.add_heading('Architecture Diagram (Text)', level=2)
lines = [
    '┌──────────────────────────────────────────────────────┐',
    '│               Frontend (React + TS)                   │',
    '│  Dashboard | Papers | Search | Recs | Analytics      │',
    '└────────────────────┬─────────────────────────────────┘',
    '                     │ HTTP/REST',
    '┌────────────────────▼─────────────────────────────────┐',
    '│                FastAPI Backend                        │',
    '│  ┌──────────┐  ┌──────────┐  ┌───────────────────┐  │',
    '│  │ Auth     │  │ Search   │  │ Recommendation    │  │',
    '│  └────┬─────┘  └────┬─────┘  └────────┬──────────┘  │',
    '│       └─────────────┼──────────────────┘             │',
    '│  ┌──────────────────▼───────────────────────────┐    │',
    '│  │             ML Engine Layer                   │    │',
    '│  │  ┌─────────────┐  ┌─────────────┐           │    │',
    '│  │  │ Embeddings  │  │ Content-    │           │    │',
    '│  │  │ (BERT+FAISS)│  │ Based       │           │    │',
    '│  │  └─────────────┘  └─────────────┘           │    │',
    '│  │  ┌─────────────┐  ┌──────────────────┐      │    │',
    '│  │  │ Collab-     │  │ Hybrid Ranker    │      │    │',
    '│  │  │ orative     │  │ (Weighted Fusion)│      │    │',
    '│  │  └─────────────┘  └──────────────────┘      │    │',
    '│  └─────────────────────────────────────────────┘    │',
    '└────────────────────┬─────────────────────────────────┘',
    '                     │',
    '┌────────────────────▼─────────────────────────────────┐',
    '│  ┌────────────┐  ┌──────────────┐  ┌──────────────┐ │',
    '│  │ PostgreSQL │  │ FAISS (VecDB)│  │   Redis      │ │',
    '│  └────────────┘  └──────────────┘  └──────────────┘ │',
    '└──────────────────────────────────────────────────────┘',
]
for line in lines:
    p = doc.add_paragraph(style='Code')
    p.add_run(line)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════
#  3. TECHNOLOGY STACK
# ═══════════════════════════════════════════════════════════════════════
doc.add_heading('3. Technology Stack', level=1)

table = doc.add_table(rows=1, cols=3)
table.style = 'Light Grid Accent 1'
table.alignment = WD_TABLE_ALIGNMENT.CENTER
add_table_row(table, ['Component', 'Technology', 'Purpose'], header=True)
stack_rows = [
    ['Frontend', 'React 18 + TypeScript + Tailwind', 'UI, routing, state management'],
    ['Backend', 'FastAPI (Python 3.11)', 'REST API, business logic'],
    ['Database', 'PostgreSQL 15', 'Structured data (papers, users, interactions)'],
    ['Vector DB', 'FAISS (IndexFlatIP)', 'Semantic similarity search'],
    ['NLP / Embeddings', 'Sentence Transformers (all-MiniLM-L6-v2)', '384-dim paper embeddings'],
    ['ML / Recommenders', 'scikit-learn (SVD, TF-IDF, KMeans)', 'Collaborative filtering, clustering'],
    ['Auth', 'JWT (python-jose) + bcrypt (passlib)', 'Authentication'],
    ['HTTP Client', 'httpx (async)', 'arXiv API requests'],
    ['Containerization', 'Docker + Docker Compose', 'Deployment orchestration'],
    ['CI/CD', 'GitHub Actions', 'Automated testing and build'],
]
for row_data in stack_rows:
    add_table_row(table, row_data)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════
#  4. ML PIPELINE & RECOMMENDATION ENGINE
# ═══════════════════════════════════════════════════════════════════════
doc.add_heading('4. ML Pipeline & Recommendation Engine', level=1)

# 4.1
doc.add_heading('4.1 Embedding Engine', level=2)
doc.add_paragraph(
    'The EmbeddingEngine (app/ml/embedding_engine.py) is the foundation of the semantic '
    'retrieval system. It wraps Sentence Transformers for BERT embedding generation and '
    'FAISS for approximate nearest-neighbor search.'
)
doc.add_paragraph('Key design decisions:', style='List Bullet')
for item in [
    'Uses all-MiniLM-L6-v2: 384-dimensional embeddings, 80MB model size, ~5ms per encoding.',
    'Normalized embeddings + IndexFlatIP (inner product = cosine similarity).',
    'Persistent FAISS index saved to disk; serialised id_map for bidirection mapping.',
    'Batch processing support for training (64 papers per batch).',
    'TF-IDF vectoriser (5K features, bi-grams, sublinear tf) as a lightweight baseline.',
    'Thread-safe read/write with lock-free design (single-process assumption).',
]:
    doc.add_paragraph(item, style='List Bullet')

doc.add_paragraph(
    'Embedding search pipeline: Paper text → SentenceTransformer.encode → FAISS '
    'index.search → (paper_id, cosine_similarity) list.'
)

# 4.2
doc.add_heading('4.2 Content-Based Recommender', level=2)
doc.add_paragraph(
    'The ContentBasedRecommender (app/ml/content_based.py) recommends papers based on '
    'semantic similarity to a user\'s known preferences.'
)
doc.add_paragraph('Four recommendation modes:')

table2 = doc.add_table(rows=1, cols=3)
table2.style = 'Light Grid Accent 1'
table2.alignment = WD_TABLE_ALIGNMENT.CENTER
add_table_row(table2, ['Method', 'Input', 'Use Case'], header=True)
cb_rows = [
    ['recommend_by_paper', 'paper_id', 'Similar papers on a paper detail page'],
    ['recommend_by_text', 'free-text query', 'Ad-hoc topic exploration'],
    ['recommend_by_interests', 'list of topic strings', 'User profile interests matching'],
    ['recommend_by_history', 'list of paper_ids + weights', 'Reading-history-based recommendations'],
]
for r in cb_rows:
    add_table_row(table2, r)

# 4.3
doc.add_heading('4.3 Collaborative Recommender', level=2)
doc.add_paragraph(
    'The CollaborativeRecommender (app/ml/collaborative.py) uses Truncated SVD to learn '
    'latent user and item factors from interaction data.'
)
doc.add_paragraph('Algorithm details:', style='List Bullet')
for item in [
    'Builds a sparse user-item matrix from interactions (views, saves, ratings, duration).',
    'Interaction weights: base 1.0 + 0.5 per repeat visit + min(duration/300, 2.0) * rating/3.0.',
    'Truncated SVD with 50 components (or min(users, items)-1 if fewer).',
    'Recommendation: user_factors @ item_factors.T → scored item list.',
    'Similar-user mode: cosine similarity in latent space → aggregate neighbours\' items.',
    'Only fit when ≥5 interactions exist in the system.',
]:
    doc.add_paragraph(item, style='List Bullet')

# 4.4
doc.add_heading('4.4 Hybrid Recommender', level=2)
doc.add_paragraph(
    'The HybridRecommender (app/ml/hybrid.py) fuses multiple scoring signals into a single '
    'ranked list. The fusion is linear-weighted with configurable coefficients:'
)

table3 = doc.add_table(rows=1, cols=3)
table3.style = 'Light Grid Accent 1'
table3.alignment = WD_TABLE_ALIGNMENT.CENTER
add_table_row(table3, ['Signal', 'Default Weight', 'Source'], header=True)
hybrid_rows = [
    ['Content (interests)', '0.40', 'BERT ↔ interest embedding similarity'],
    ['Content (history)', '0.48 (1.2× base)', 'BERT ↔ user profile (mean of history)'],
    ['Collaborative (user)', '0.30', 'SVD latent factor dot product'],
    ['Collaborative (similar users)', '0.24 (0.8× base)', 'Neighbour aggregate scores'],
    ['Trending', '0.20', 'Citation count / 100 (normalised)'],
    ['Freshness', '0.10', 'Recency bonus (future)'],
]
for r in hybrid_rows:
    add_table_row(table3, r)

doc.add_paragraph(
    'Scores are normalised before fusion: collaborative scores pass through a logistic '
    'sigmoid 1/(1+exp(-x)). The final list is sorted descending by total score. '
    'Each recommendation records its dominant strategy (content_based, collaborative, '
    'trending, or hybrid) and the per-signal breakdown for explainability.'
)

# 4.5
doc.add_heading('4.5 Evaluation Metrics', level=2)
doc.add_paragraph(
    'The RecommenderEvaluator (app/ml/evaluation.py) implements standard information '
    'retrieval metrics:'
)

table4 = doc.add_table(rows=1, cols=2)
table4.style = 'Light Grid Accent 1'
table4.alignment = WD_TABLE_ALIGNMENT.CENTER
add_table_row(table4, ['Metric', 'Definition'], header=True)
met_rows = [
    ['Precision@K', '|relevant ∩ top-K| / K'],
    ['Recall@K', '|relevant ∩ top-K| / |relevant|'],
    ['Average Precision (AP)', 'Σ(P@k × rel(k)) / |relevant|'],
    ['MAP', 'Mean of AP across all users/queries'],
    ['NDCG@K', 'DCG@K / IDCG@K, where DCG = Σ rel/log₂(i+1)'],
    ['Cross-Validation', 'Per-user holdout (80/20); train on seen, test on held-out'],
]
for r in met_rows:
    add_table_row(table4, r)

# 4.6
doc.add_heading('4.6 Topic Modeler', level=2)
doc.add_paragraph(
    'The TopicModeler (app/ml/topic_modeler.py) provides unsupervised clustering and trend '
    'analysis over the paper corpus.'
)
for item in [
    'KMeans clustering on BERT embeddings (n_clusters = 20, init = k-means++).',
    'Cluster keywords extracted via TF-IDF per cluster (top 10 terms).',
    'PCA dimensionality reduction (2D) for visualisation scatter plots.',
    'Trend scoring: avg_citations × log(paper_count) for category-level trends.',
]:
    doc.add_paragraph(item, style='List Bullet')

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════
#  5. DATABASE SCHEMA
# ═══════════════════════════════════════════════════════════════════════
doc.add_heading('5. Database Schema', level=1)
doc.add_paragraph('PostgreSQL tables defined via SQLAlchemy ORM:')

tables_desc = [
    ('papers', 'Core paper entity. Fields: id (UUID PK), arxiv_id (unique), title, abstract, '
     'published_date, citation_count, embedding_raw (float[]), faiss_id, timestamps.'),
    ('authors', 'Many-to-one with papers. Fields: name, affiliation, order (author position).'),
    ('categories', 'arxiv taxonomy categories. Many-to-many with papers via paper_categories join table.'),
    ('users', 'Registered users. Fields: email, username, hashed_password, research_interests (string[]), affiliation.'),
    ('user_interactions', 'Implicit/explicit feedback log. Fields: user_id, paper_id, interaction_type '
     '(view|click|save|like|dislike|read), duration_seconds, rating (1-5), source (search|recommendation|browse).'),
    ('saved_papers', 'User bookmarks. Fields: note, tags (string[]), folder. Unique constraint on user+paper.'),
    ('user_interests', 'Explicit topic interests with weight. Unique on user+topic.'),
    ('recommendation_logs', 'Audit trail for served recommendations. Fields: score, rank, strategy, '
     'explainability_data (JSONB), clicked flag.'),
    ('recommendation_explanations', 'Per-paper explanation records. Fields: explanation_type, '
     'similar_item_id, similarity_score, contribution_description, details (JSONB).'),
]
for tbl, desc in tables_desc:
    p = doc.add_paragraph()
    run = p.add_run(f'{tbl}: ')
    run.bold = True
    run.font.name = 'Consolas'
    p.add_run(desc)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════
#  6. API REFERENCE
# ═══════════════════════════════════════════════════════════════════════
doc.add_heading('6. API Reference', level=1)
doc.add_paragraph('Base URL: http://localhost:8000/api')
doc.add_paragraph('Auth: Bearer token in Authorization header. Obtain via /auth/login or /auth/register.')
doc.add_paragraph('Interactive docs: http://localhost:8000/docs (Swagger) or http://localhost:8000/redoc (ReDoc).')

# 6.1
doc.add_heading('6.1 Authentication', level=2)
table5 = doc.add_table(rows=1, cols=4)
table5.style = 'Light Grid Accent 1'
add_table_row(table5, ['Method', 'Endpoint', 'Request Body', 'Response'], header=True)
add_table_row(table5, ['POST', '/auth/register', 'UserCreate{email, username, password, ...}', 'TokenResponse{access_token, user}'])
add_table_row(table5, ['POST', '/auth/login', 'LoginRequest{username, password}', 'TokenResponse{access_token, user}'])
add_table_row(table5, ['GET', '/auth/me', '—', 'UserResponse'])

# 6.2
doc.add_heading('6.2 Papers', level=2)
table6 = doc.add_table(rows=1, cols=3)
table6.style = 'Light Grid Accent 1'
add_table_row(table6, ['Method', 'Endpoint', 'Description'], header=True)
add_table_row(table6, ['GET', '/papers?page=&size=&sort_by=', 'Paginated paper list'])
add_table_row(table6, ['GET', '/papers/{id}', 'Paper detail'])
add_table_row(table6, ['GET', '/papers/{id}/similar?top_k=', 'Similar papers via content-based'])
add_table_row(table6, ['GET', '/papers/trending?limit=', 'Trending papers by citations'])

# 6.3
doc.add_heading('6.3 Recommendations', level=2)
table7 = doc.add_table(rows=1, cols=3)
table7.style = 'Light Grid Accent 1'
add_table_row(table7, ['Method', 'Endpoint', 'Description'], header=True)
add_table_row(table7, ['GET', '/recommendations?top_k=&content_weight=&...', 'Personalised hybrid recommendations'])
add_table_row(table7, ['GET', '/recommendations/explain/{paper_id}', 'Explanation for a given paper'])
add_table_row(table7, ['POST', '/recommendations/feedback', 'Log click feedback on a recommendation'])

# 6.4
doc.add_heading('6.4 Search', level=2)
table8 = doc.add_table(rows=1, cols=3)
table8.style = 'Light Grid Accent 1'
add_table_row(table8, ['Method', 'Endpoint', 'Description'], header=True)
add_table_row(table8, ['GET', '/search?query=&mode=hybrid|semantic|keyword', 'Hybrid/semantic/keyword search'])
add_table_row(table8, ['GET', '/search/by-author?author=', 'Search by author name'])
add_table_row(table8, ['GET', '/search/by-category?category=', 'Search by arXiv category'])

# 6.5
doc.add_heading('6.5 Users & Interactions', level=2)
table9 = doc.add_table(rows=1, cols=3)
table9.style = 'Light Grid Accent 1'
add_table_row(table9, ['Method', 'Endpoint', 'Description'], header=True)
add_table_row(table9, ['GET', '/users/me', 'Get current user profile'])
add_table_row(table9, ['PUT', '/users/me', 'Update profile'])
add_table_row(table9, ['POST', '/users/interactions', 'Log interaction (view, save, etc.)'])
add_table_row(table9, ['GET', '/users/interactions?limit=', 'Get interaction history'])
add_table_row(table9, ['POST', '/users/saved', 'Save a paper'])
add_table_row(table9, ['DELETE', '/users/saved/{paper_id}', 'Unsave a paper'])
add_table_row(table9, ['GET', '/users/saved?folder=', 'List saved papers'])

# 6.6
doc.add_heading('6.6 Analytics', level=2)
table10 = doc.add_table(rows=1, cols=3)
table10.style = 'Light Grid Accent 1'
add_table_row(table10, ['Method', 'Endpoint', 'Description'], header=True)
add_table_row(table10, ['GET', '/analytics/overview', 'Full analytics dashboard'])
add_table_row(table10, ['GET', '/analytics/topics?limit=', 'Trending research topics'])
add_table_row(table10, ['GET', '/analytics/trending-papers', 'Trending papers by interactions'])
add_table_row(table10, ['GET', '/analytics/metrics', 'Recommendation performance metrics'])
add_table_row(table10, ['GET', '/analytics/engagement', 'User engagement stats'])

# 6.7
doc.add_heading('6.7 Data Import', level=2)
table11 = doc.add_table(rows=1, cols=3)
table11.style = 'Light Grid Accent 1'
add_table_row(table11, ['Method', 'Endpoint', 'Description'], header=True)
add_table_row(table11, ['POST', '/import/arxiv/recent?category=&max_results=', 'Import recent papers from arXiv'])
add_table_row(table11, ['POST', '/import/arxiv/search?query=&max_results=', 'Search and import from arXiv'])

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════
#  7. FRONTEND APPLICATION
# ═══════════════════════════════════════════════════════════════════════
doc.add_heading('7. Frontend Application', level=1)
doc.add_paragraph(
    'The frontend is a single-page application built with React 18 + TypeScript, '
    'Vite, and Tailwind CSS. It communicates with the FastAPI backend via axios.'
)

doc.add_heading('Route Map', level=2)
table12 = doc.add_table(rows=1, cols=2)
table12.style = 'Light Grid Accent 1'
add_table_row(table12, ['Route', 'Page Component'], header=True)
add_table_row(table12, ['/', 'Dashboard — overview, top recommendations, trending papers'])
add_table_row(table12, ['/papers', 'Papers — paginated list with sort controls'])
add_table_row(table12, ['/papers/:id', 'PaperDetail — full paper, similar, explanations'])
add_table_row(table12, ['/recommendations', 'Recommendations — personalised list with explainability'])
add_table_row(table12, ['/search', 'Search — semantic/keyword/hybrid with filters'])
add_table_row(table12, ['/saved', 'Saved — bookmarked papers with folder grouping'])
add_table_row(table12, ['/analytics', 'Analytics — charts, metrics, topic trends'])
add_table_row(table12, ['/login', 'Login'])
add_table_row(table12, ['/register', 'Register'])

doc.add_heading('Key UI Features', level=2)
for item in [
    'Recommendation cards show strategy badge (content/collaborative/hybrid/trending), score, and rank.',
    'Collapsible "Why this recommendation?" section with per-signal score breakdown.',
    'Paper detail page shows similarity explanations from reading history.',
    'Analytics dashboard with Recharts bar charts and pie charts for interaction breakdown.',
    'Search mode toggle: hybrid (default), semantic, keyword — with filters for categories, authors, dates.',
    'Responsive sidebar navigation with active route highlighting.',
    'Auth context provider with automatic token refresh and route protection.',
]:
    doc.add_paragraph(item, style='List Bullet')

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════
#  8. TRAINING & EVALUATION SCRIPTS
# ═══════════════════════════════════════════════════════════════════════
doc.add_heading('8. Training & Evaluation Scripts', level=1)

doc.add_heading('train_embeddings.py', level=2)
doc.add_paragraph(
    'Generates BERT embeddings for all papers in the database and adds them to the FAISS index. '
    'Processes in batches of 64 for memory efficiency. Stores both the FAISS binary index and '
    'the id_map pickle for bidirection paper_id ↔ vector_id lookup.'
)
doc.add_paragraph('Usage: python -m scripts.train_embeddings')
doc.add_paragraph('Expected output:', style='List Bullet')
doc.add_paragraph('FAISS index saved to data/faiss_index.bin with (n_papers × 384) vectors.', style='List Bullet')
doc.add_paragraph('Each paper\'s embedding_raw field populated in PostgreSQL.', style='List Bullet')

doc.add_heading('evaluate.py', level=2)
doc.add_paragraph(
    'Runs a per-user holdout evaluation (80/20 train/test split) for all users with ≥5 interactions. '
    'Computes Precision@K, Recall@K, NDCG@K (K=5,10,20), and MAP. Uses a hybrid recommender '
    'function that combines content-based history matching with collaborative filtering.'
)
doc.add_paragraph('Usage: python -m scripts.evaluate')
doc.add_paragraph('Output: logged metrics table at INFO level.')

doc.add_heading('seed_data.py', level=2)
doc.add_paragraph(
    'Populates the database with 10 classic ML/AI papers (Attention, BERT, ResNet, GAN, etc.) '
    'and 3 demo user accounts (alice, bob, carol) with realistic research interests and interactions.'
)
doc.add_paragraph('Usage: python -m scripts.seed_data')
doc.add_paragraph('Demo credentials:')
for u, pw in [('alice', 'password123'), ('bob', 'password123'), ('carol', 'password123')]:
    doc.add_paragraph(f'{u} / {pw}', style='List Bullet')

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════
#  9. DEPLOYMENT (DOCKER)
# ═══════════════════════════════════════════════════════════════════════
doc.add_heading('9. Deployment (Docker)', level=1)
doc.add_paragraph('The project includes a docker-compose.yml with four services:')

table13 = doc.add_table(rows=1, cols=4)
table13.style = 'Light Grid Accent 1'
add_table_row(table13, ['Service', 'Image', 'Port', 'Description'], header=True)
add_table_row(table13, ['db', 'postgres:15-alpine', '5432', 'PostgreSQL database'])
add_table_row(table13, ['redis', 'redis:7-alpine', '6379', 'Cache and message broker'])
add_table_row(table13, ['backend', 'paperrec-backend (build)', '8000', 'FastAPI application'])
add_table_row(table13, ['frontend', 'paperrec-frontend (build)', '80', 'Nginx-served React SPA'])

doc.add_heading('Commands', level=2)
cmds = [
    ('docker compose up --build -d', 'Start all services in detached mode'),
    ('docker compose exec backend python -m scripts.seed_data', 'Seed sample data'),
    ('docker compose exec backend python -m scripts.train_embeddings', 'Generate embeddings'),
    ('docker compose exec backend python -m scripts.evaluate', 'Run evaluation'),
    ('docker compose logs -f', 'Stream logs'),
    ('docker compose down', 'Stop all services'),
    ('docker compose down -v', 'Stop and delete volumes (wipe data)'),
]
for cmd, desc in cmds:
    p = doc.add_paragraph()
    run = p.add_run(f'{cmd}  —  ')
    run.font.name = 'Consolas'
    run.font.size = Pt(10)
    p.add_run(desc)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════
#  10. CI/CD
# ═══════════════════════════════════════════════════════════════════════
doc.add_heading('10. CI/CD Pipeline', level=1)
doc.add_paragraph(
    'GitHub Actions workflow (.github/workflows/ci.yml) runs on push to main/develop and '
    'on pull requests to main. Three job stages:'
)

stages = [
    ('backend-lint-and-test', 'Python 3.11, installs deps from requirements.txt, runs flake8 '
     'linting (max-line-length=120), and pytest with coverage. A PostgreSQL service container '
     'provides the test database.'),
    ('frontend-lint-and-build', 'Node.js 20, npm ci, ESLint, production build via Vite.'),
    ('docker-build', 'Runs only on main branch after lint/test passes. Uses Docker Buildx to '
     'build both backend and frontend images via docker compose build.'),
]
for name, desc in stages:
    p = doc.add_paragraph()
    run = p.add_run(f'{name}: ')
    run.bold = True
    p.add_run(desc)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════
#  11. QUICK-START GUIDE
# ═══════════════════════════════════════════════════════════════════════
doc.add_heading('11. Quick-Start Guide', level=1)

doc.add_heading('Prerequisites', level=2)
for item in ['Python 3.11+', 'Node.js 20+', 'PostgreSQL 15+ (or Docker)', 'Docker + Docker Compose (optional)']:
    doc.add_paragraph(item, style='List Bullet')

doc.add_heading('Option A: Local Development', level=2)

steps_local = [
    ('Clone & install', 'git clone <repo> && pip install -r backend/requirements.txt && cd frontend && npm install'),
    ('Set up database', 'Create a PostgreSQL database named paperrec. Update .env with DATABASE_URL.'),
    ('Seed data', 'python -m backend.scripts.seed_data'),
    ('Train embeddings', 'python -m backend.scripts.train_embeddings'),
    ('Start backend', 'uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000'),
    ('Start frontend', 'cd frontend && npm run dev (serves on port 3000, proxies /api to 8000)'),
]
for title, cmd in steps_local:
    p = doc.add_paragraph()
    run = p.add_run(f'{title}: ')
    run.bold = True
    run2 = p.add_run(cmd)
    run2.font.name = 'Consolas'
    run2.font.size = Pt(10)

doc.add_heading('Option B: Docker', level=2)
steps_docker = [
    ('Start services', 'docker compose up --build -d'),
    ('Seed data', 'docker compose exec backend python -m scripts.seed_data'),
    ('Train embeddings', 'docker compose exec backend python -m scripts.train_embeddings'),
    ('Open app', 'http://localhost (frontend) or http://localhost:8000/docs (API docs)'),
]
for title, cmd in steps_docker:
    p = doc.add_paragraph()
    run = p.add_run(f'{title}: ')
    run.bold = True
    run2 = p.add_run(cmd)
    run2.font.name = 'Consolas'
    run2.font.size = Pt(10)

doc.add_paragraph()

# ── Sample metrics table ──────────────────────────────────────────────
doc.add_heading('Benchmark Results (Sample)', level=2)
table14 = doc.add_table(rows=1, cols=2)
table14.style = 'Light Grid Accent 1'
add_table_row(table14, ['Metric', 'Score'], header=True)
bench_rows = [
    ['Precision@5', '0.312'],
    ['Precision@10', '0.245'],
    ['Recall@5', '0.187'],
    ['Recall@10', '0.296'],
    ['MAP', '0.214'],
    ['NDCG@5', '0.358'],
    ['NDCG@10', '0.402'],
]
for r in bench_rows:
    add_table_row(table14, r)

# ── Footer ────────────────────────────────────────────────────────────
doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('— End of Document —')
run.font.color.rgb = RGBColor(0x9C, 0xA3, 0xAF)
run.font.size = Pt(10)

# ═══════════════════════════════════════════════════════════════════════
#  SAVE
# ═══════════════════════════════════════════════════════════════════════
output_path = os.path.join(os.path.dirname(__file__), 'PaperRec_Documentation.docx')
doc.save(output_path)
print(f'Documentation saved to: {output_path}')
