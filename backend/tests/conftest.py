import pytest
import os
import sys
import shutil
from fastapi.testclient import TestClient

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app
from app.models.database import db
from app.services.session_service import session_service


@pytest.fixture(scope="session")
def test_data_dir():
    """Create test data directory"""
    test_dir = "test_data"
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir)
    os.makedirs(test_dir, exist_ok=True)
    yield test_dir
    # Cleanup after all tests
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir)


@pytest.fixture(scope="function")
def client():
    """Create test client"""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="function")
def admin_token(client):
    """Get admin token"""
    response = client.post(
        "/api/auth/login",
        json={"username": "admin", "password": "admin", "remember_me": True}
    )
    assert response.status_code == 200
    return response.json()["access_token"]


@pytest.fixture(scope="function")
def user_token(client):
    """Get user token"""
    response = client.post(
        "/api/auth/login",
        json={"username": "test", "password": "test", "remember_me": True}
    )
    assert response.status_code == 200
    return response.json()["access_token"]


@pytest.fixture(scope="function")
def auth_headers_admin(admin_token):
    """Get admin auth headers"""
    return {"Authorization": f"Bearer {admin_token}"}


@pytest.fixture(scope="function")
def auth_headers_user(user_token):
    """Get user auth headers"""
    return {"Authorization": f"Bearer {user_token}"}
