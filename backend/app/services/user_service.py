import uuid
import logging
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy import func
from passlib.context import CryptContext
from jose import jwt

from app.config import settings
from app.models.user import User, UserInterest, UserInteraction, SavedPaper
from app.models.paper import Paper

logger = logging.getLogger(__name__)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserService:
    def __init__(self, db: Session):
        self.db = db

    def create_user(self, email: str, username: str, password: str,
                    full_name: str = None, affiliation: str = None,
                    research_interests: list[str] = None) -> User:
        existing = self.db.query(User).filter(
            (User.email == email) | (User.username == username)
        ).first()
        if existing:
            raise ValueError("User with this email or username already exists")

        user = User(
            email=email,
            username=username,
            hashed_password=pwd_context.hash(password),
            full_name=full_name,
            affiliation=affiliation,
            research_interests=research_interests or [],
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def authenticate(self, username: str, password: str) -> Optional[User]:
        user = self.db.query(User).filter(
            (User.username == username) | (User.email == username)
        ).first()
        if not user or not pwd_context.verify(password, user.hashed_password):
            return None
        return user

    def create_token(self, user: User) -> str:
        payload = {
            "sub": str(user.id),
            "username": user.username,
            "exp": datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
        }
        return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    def get_by_id(self, user_id: uuid.UUID) -> Optional[User]:
        return self.db.query(User).filter(User.id == user_id).first()

    def update_interests(self, user_id: uuid.UUID, interests: list[str]):
        user = self.get_by_id(user_id)
        if user:
            user.research_interests = interests
            self.db.commit()

    def add_interaction(self, user_id: uuid.UUID, paper_id: uuid.UUID,
                        interaction_type: str, duration_seconds: int = None,
                        rating: int = None, source: str = "browse") -> UserInteraction:
        interaction = UserInteraction(
            user_id=user_id,
            paper_id=paper_id,
            interaction_type=interaction_type,
            duration_seconds=duration_seconds,
            rating=rating,
            source=source,
        )
        self.db.add(interaction)
        self.db.commit()
        self.db.refresh(interaction)
        return interaction

    def save_paper(self, user_id: uuid.UUID, paper_id: uuid.UUID,
                   note: str = None, tags: list[str] = None,
                   folder: str = "default") -> SavedPaper:
        existing = self.db.query(SavedPaper).filter(
            SavedPaper.user_id == user_id,
            SavedPaper.paper_id == paper_id,
        ).first()
        if existing:
            return existing

        saved = SavedPaper(
            user_id=user_id,
            paper_id=paper_id,
            note=note,
            tags=tags or [],
            folder=folder,
        )
        self.db.add(saved)
        self.db.commit()
        self.db.refresh(saved)
        return saved

    def unsave_paper(self, user_id: uuid.UUID, paper_id: uuid.UUID):
        self.db.query(SavedPaper).filter(
            SavedPaper.user_id == user_id,
            SavedPaper.paper_id == paper_id,
        ).delete()
        self.db.commit()

    def get_saved_papers(self, user_id: uuid.UUID, folder: str = None) -> list[SavedPaper]:
        q = self.db.query(SavedPaper).filter(SavedPaper.user_id == user_id)
        if folder:
            q = q.filter(SavedPaper.folder == folder)
        return q.order_by(SavedPaper.saved_at.desc()).all()

    def get_interaction_history(self, user_id: uuid.UUID,
                                 limit: int = 100) -> list[UserInteraction]:
        return (
            self.db.query(UserInteraction)
            .filter(UserInteraction.user_id == user_id)
            .order_by(UserInteraction.created_at.desc())
            .limit(limit)
            .all()
        )

    def get_interacted_paper_ids(self, user_id: uuid.UUID) -> list[str]:
        interactions = (
            self.db.query(UserInteraction.paper_id)
            .filter(UserInteraction.user_id == user_id)
            .distinct()
            .all()
        )
        return [str(row[0]) for row in interactions]

    def get_interaction_weights(self, user_id: uuid.UUID) -> dict[str, float]:
        weights = {}
        interactions = (
            self.db.query(
                UserInteraction.paper_id,
                func.count(UserInteraction.id).label("count"),
                func.avg(UserInteraction.duration_seconds).label("avg_duration"),
            )
            .filter(UserInteraction.user_id == user_id)
            .group_by(UserInteraction.paper_id)
            .all()
        )

        for row in interactions:
            weight = row.count * 0.5
            if row.avg_duration and row.avg_duration > 30:
                weight += min(row.avg_duration / 300, 2.0)
            weights[str(row.paper_id)] = weight

        return weights
