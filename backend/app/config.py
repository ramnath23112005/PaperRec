from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    APP_NAME: str = "PaperRec - Research Paper Recommendation System"
    VERSION: str = "1.0.0"
    DEBUG: bool = False

    DATABASE_URL: str = "postgresql://paperrec:paperrec@localhost:5432/paperrec"
    REDIS_URL: str = "redis://localhost:6379/0"

    SECRET_KEY: str = "change-me-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7

    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    EMBEDDING_DIM: int = 384
    FAISS_INDEX_PATH: str = "data/faiss_index.bin"
    FAISS_ID_MAP_PATH: str = "data/faiss_id_map.pkl"

    TOP_K_RECOMMENDATIONS: int = 20
    CONTENT_WEIGHT: float = 0.4
    COLLABORATIVE_WEIGHT: float = 0.3
    TRENDING_WEIGHT: float = 0.2
    FRESHNESS_WEIGHT: float = 0.1

    ARXIV_BASE_URL: str = "http://export.arxiv.org/api/query"
    MAX_PAPERS_TO_IMPORT: int = 10000
    BATCH_SIZE: int = 100

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
