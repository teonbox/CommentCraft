"""Tests for authentication endpoints."""
import pytest
from fastapi.testclient import TestClient

def test_login_success(test_client):
    """Test successful login."""
    response = test_client.post(
        "/api/auth/login",
        json={"username": "test", "password": "test", "remember_me": False}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["username"] == "test"
    assert data["user"]["role"] == "user"

def test_login_with_remember_me(test_client):
    """Test login with remember me option."""
    response = test_client.post(
        "/api/auth/login",
        json={"username": "admin", "password": "admin", "remember_me": True}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data

def test_login_invalid_credentials(test_client):
    """Test login with invalid credentials."""
    response = test_client.post(
        "/api/auth/login",
        json={"username": "test", "password": "wrongpassword", "remember_me": False}
    )
    assert response.status_code == 401

def test_login_nonexistent_user(test_client):
    """Test login with non-existent user."""
    response = test_client.post(
        "/api/auth/login",
        json={"username": "nonexistent", "password": "password", "remember_me": False}
    )
    assert response.status_code == 401
