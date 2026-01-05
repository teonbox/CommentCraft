import pytest
from fastapi.testclient import TestClient


def test_login_success(client):
    """Test successful login"""
    response = client.post(
        "/api/auth/login",
        json={"username": "test", "password": "test", "remember_me": False}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_with_remember_me(client):
    """Test login with remember me"""
    response = client.post(
        "/api/auth/login",
        json={"username": "test", "password": "test", "remember_me": True}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data


def test_login_invalid_credentials(client):
    """Test login with invalid credentials"""
    response = client.post(
        "/api/auth/login",
        json={"username": "test", "password": "wrong", "remember_me": False}
    )
    assert response.status_code == 401


def test_login_nonexistent_user(client):
    """Test login with non-existent user"""
    response = client.post(
        "/api/auth/login",
        json={"username": "nonexistent", "password": "password", "remember_me": False}
    )
    assert response.status_code == 401


def test_logout(client, user_token):
    """Test logout"""
    response = client.post(
        "/api/auth/logout",
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert response.status_code == 200


def test_admin_login(client):
    """Test admin login"""
    response = client.post(
        "/api/auth/login",
        json={"username": "admin", "password": "admin", "remember_me": False}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
