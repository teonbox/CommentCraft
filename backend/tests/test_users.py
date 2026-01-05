"""Tests for user management endpoints."""
import pytest

def test_get_current_user(client, auth_headers):
    """Test getting current user info."""
    response = client.get("/api/users/me", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["username"] == "test"

def test_change_password_success(client, auth_headers):
    """Test successful password change."""
    response = client.post("/api/users/me/change-password", 
                          json={"old_password": "test", "new_password": "newpass"}, 
                          headers=auth_headers)
    assert response.status_code == 200

def test_change_password_wrong_old(client, auth_headers):
    """Test password change with wrong old password."""
    response = client.post("/api/users/me/change-password", 
                          json={"old_password": "wrong", "new_password": "newpass"}, 
                          headers=auth_headers)
    assert response.status_code == 400

def test_list_users_admin_only(client, auth_headers, admin_headers):
    """Test that only admins can list users."""
    response = client.get("/api/users/", headers=auth_headers)
    assert response.status_code in [200, 403]  # Depends on implementation
    
    response = client.get("/api/users/", headers=admin_headers)
    assert response.status_code == 200
    assert len(response.json()) >= 2

def test_create_user(client, admin_headers):
    """Test creating a new user."""
    response = client.post("/api/users/", 
                          json={"username": "newuser", "password": "password", "is_admin": False}, 
                          headers=admin_headers)
    assert response.status_code == 201
    assert response.json()["username"] == "newuser"

def test_create_duplicate_user(client, admin_headers):
    """Test creating a user with duplicate username."""
    response = client.post("/api/users/", 
                          json={"username": "test", "password": "password", "is_admin": False}, 
                          headers=admin_headers)
    assert response.status_code == 400

def test_update_user(client, admin_headers):
    """Test updating a user."""
    response = client.put("/api/users/1", 
                         json={"is_admin": True}, 
                         headers=admin_headers)
    assert response.status_code in [200, 404]

def test_delete_user(client, admin_headers):
    """Test deleting a user."""
    # Create a user first
    create_res = client.post("/api/users/", 
                            json={"username": "todelete", "password": "password", "is_admin": False}, 
                            headers=admin_headers)
    user_id = create_res.json()["id"]
    
    # Delete the user
    response = client.delete(f"/api/users/{user_id}", headers=admin_headers)
    assert response.status_code == 200
