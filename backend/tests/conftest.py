"""Pytest configuration and fixtures."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, User, Prompt
from main import app
import os

@pytest.fixture(scope="function")
def test_db():
    """Create test database."""
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    # Create test users
    test_user = User(username="test", hashed_password=User.hash_password("test"), is_admin=False)
    admin_user = User(username="admin", hashed_password=User.hash_password("admin"), is_admin=True)
    db.add(test_user)
    db.add(admin_user)
    
    # Create test prompts
    prompts = [
        Prompt(platform="dianping", prompt_type="title", content="Test title prompt", is_active=True),
        Prompt(platform="dianping", prompt_type="comment", content="Test comment prompt {images}", is_active=True),
    ]
    db.add_all(prompts)
    db.commit()
    
    yield db
    db.close()

@pytest.fixture
def client(test_db):
    """Create test client."""
    app.state.SessionLocal = lambda: test_db
    return TestClient(app)

@pytest.fixture
def auth_headers(client):
    """Get authentication headers for test user."""
    response = client.post("/api/auth/login", json={"username": "test", "password": "test", "remember_me": False})
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def admin_headers(client):
    """Get authentication headers for admin user."""
    response = client.post("/api/auth/login", json={"username": "admin", "password": "admin", "remember_me": False})
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
