import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr
    username: str
    password: str
    full_name: Optional[str] = None
    affiliation: Optional[str] = None
    research_interests: list[str] = []


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    affiliation: Optional[str] = None
    research_interests: Optional[list[str]] = None


class UserResponse(BaseModel):
    id: uuid.UUID
    email: str
    username: str
    full_name: Optional[str]
    affiliation: Optional[str]
    research_interests: list[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class UserInterestCreate(BaseModel):
    topic: str
    weight: float = 1.0


class UserInterestResponse(BaseModel):
    id: uuid.UUID
    topic: str
    weight: float

    class Config:
        from_attributes = True


class UserInteractionCreate(BaseModel):
    paper_id: uuid.UUID
    interaction_type: str = "view"
    duration_seconds: Optional[int] = None
    rating: Optional[int] = Field(None, ge=1, le=5)
    source: Optional[str] = "browse"


class UserInteractionResponse(BaseModel):
    id: uuid.UUID
    paper_id: uuid.UUID
    interaction_type: str
    duration_seconds: Optional[int]
    rating: Optional[int]
    source: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class SavedPaperCreate(BaseModel):
    paper_id: uuid.UUID
    note: Optional[str] = None
    tags: list[str] = []
    folder: str = "default"


class SavedPaperResponse(BaseModel):
    id: uuid.UUID
    paper_id: uuid.UUID
    note: Optional[str]
    tags: list[str]
    folder: str
    saved_at: datetime

    class Config:
        from_attributes = True
