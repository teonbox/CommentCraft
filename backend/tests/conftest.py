"""Test configuration and fixtures."""
import pytest
import tempfile
import shutil
from pathlib import Path
from fastapi.testclient import TestClient
from app.services.database import Database
from app.services.session_service import SessionService
from app.core.security import get_password_hash

@pytest.fixture
def temp_dir():
    """Create a temporary directory for tests."""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    shutil.rmtree(temp_dir)

@pytest.fixture
def test_db(temp_dir):
    """Create a test database."""
    db_path = Path(temp_dir) / "test.db"
    db = Database(str(db_path))
    return db

@pytest.fixture
def test_session_service(temp_dir):
    """Create a test session service."""
    from app.core.config import Config
    # Temporarily override data_dir
    original_get = Config.get
    Config.get = lambda self, key, default=None: temp_dir if key == 'storage.data_dir' else original_get(self, key, default)
    
    service = SessionService()
    service.data_dir = Path(temp_dir)
    yield service
    
    # Restore original get method
    Config.get = original_get

@pytest.fixture
def test_client():
    """Create a test client."""
    from main import app
    return TestClient(app)

@pytest.fixture
def admin_token(test_client):
    """Get admin access token."""
    response = test_client.post(
        "/api/auth/login",
        json={"username": "admin", "password": "admin", "remember_me": False}
    )
    return response.json()["access_token"]

@pytest.fixture
def user_token(test_client):
    """Get user access token."""
    response = test_client.post(
        "/api/auth/login",
        json={"username": "test", "password": "test", "remember_me": False}
    )
    return response.json()["access_token"]
