"""Tests for services layer."""
import sys
import os
import uuid
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pytest
from unittest.mock import Mock, patch, MagicMock

from app.services.paper_service import PaperService
from app.services.user_service import UserService
from app.services.evaluation_service import EvaluationService


class TestPaperService:
    def test_create_paper(self, db_session):
        service = PaperService(db_session)
        paper = service.create(
            title="Test Paper",
            abstract="This is a test abstract for the paper.",
            published_date=datetime.utcnow(),
            authors=[{"name": "Test Author", "affiliation": "Test Univ"}],
            categories=["cs.LG"],
        )
        assert paper.id is not None
        assert paper.title == "Test Paper"
        assert len(paper.authors) == 1
        assert len(paper.categories) == 1

    def test_get_by_id(self, db_session):
        service = PaperService(db_session)
        paper = service.create(
            title="Test",
            abstract="Abstract",
            published_date=datetime.utcnow(),
            authors=[{"name": "Author"}],
            categories=["cs.AI"],
        )
        retrieved = service.get_by_id(paper.id)
        assert retrieved is not None
        assert retrieved.id == paper.id

    def test_search(self, db_session):
        service = PaperService(db_session)
        service.create(
            title="Machine Learning Basics",
            abstract="Introduction to ML",
            published_date=datetime.utcnow(),
            authors=[{"name": "Author"}],
            categories=["cs.LG"],
        )
        results, total = service.search("Machine Learning", page=1, size=10)
        assert total >= 1
        assert any("Machine" in p.title for p in results)


class TestUserService:
    def test_create_user(self, db_session):
        service = UserService(db_session)
        user = service.create_user(
            email="test@test.com",
            username="testuser",
            password="password123",
            full_name="Test User",
            affiliation="Test Univ",
        )
        assert user.id is not None
        assert user.email == "test@test.com"

    def test_authenticate_valid(self, db_session):
        service = UserService(db_session)
        service.create_user(
            email="auth@test.com",
            username="authuser",
            password="correctpw",
        )
        user = service.authenticate("authuser", "correctpw")
        assert user is not None

    def test_authenticate_invalid(self, db_session):
        service = UserService(db_session)
        user = service.authenticate("nonexistent", "wrongpw")
        assert user is None

    def test_save_and_get_saved_paper(self, db_session):
        paper_service = PaperService(db_session)
        paper = paper_service.create(
            title="Saved Paper",
            abstract="Abstract",
            published_date=datetime.utcnow(),
            authors=[{"name": "Author"}],
            categories=["cs.LG"],
        )

        user_service = UserService(db_session)
        user = user_service.create_user(
            email="save@test.com",
            username="saveuser",
            password="pw",
        )

        saved = user_service.save_paper(user.id, paper.id)
        assert saved is not None

        saved_list = user_service.get_saved_papers(user.id)
        assert len(saved_list) == 1
        assert str(saved_list[0].paper_id) == str(paper.id)
