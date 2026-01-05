"""Tests for authentication endpoints."""
import pytest

def test_login_success(client):
    """Test successful login."""
    response = client.post("/api/auth/login", json={"username": "test", "password": "test", "remember_me": False})
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["user"]["username"] == "test"

def test_login_invalid_credentials(client):
    """Test login with invalid credentials."""
    response = client.post("/api/auth/login", json={"username": "test", "password": "wrong", "remember_me": False})
    assert response.status_code == 401

def test_login_nonexistent_user(client):
    """Test login with nonexistent user."""
    response = client.post("/api/auth/login", json={"username": "nonexistent", "password": "test", "remember_me": False})
    assert response.status_code == 401

def test_login_remember_me(client):
    """Test login with remember me option."""
    response = client.post("/api/auth/login", json={"username": "test", "password": "test", "remember_me": True})
    assert response.status_code == 200
    assert "access_token" in response.json()
