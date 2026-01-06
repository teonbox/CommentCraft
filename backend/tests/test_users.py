"""Tests for user management endpoints."""
import pytest

def test_get_current_user(test_client, user_token):
    """Test getting current user information."""
    response = test_client.get(
        "/api/users/me",
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "test"
    assert data["role"] == "user"

def test_change_password_success(test_client, user_token):
    """Test successful password change."""
    response = test_client.post(
        "/api/users/change-password",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"old_password": "test", "new_password": "newpassword"}
    )
    assert response.status_code == 200
    
    # Change it back
    test_client.post(
        "/api/users/change-password",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"old_password": "newpassword", "new_password": "test"}
    )

def test_change_password_wrong_old_password(test_client, user_token):
    """Test password change with wrong old password."""
    response = test_client.post(
        "/api/users/change-password",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"old_password": "wrongpassword", "new_password": "newpassword"}
    )
    assert response.status_code == 400

def test_list_users_as_admin(test_client, admin_token):
    """Test listing users as admin."""
    response = test_client.get(
        "/api/users/",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 2  # At least test and admin users

def test_list_users_as_user(test_client, user_token):
    """Test that regular users cannot list users."""
    response = test_client.get(
        "/api/users/",
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert response.status_code == 403

def test_create_user_as_admin(test_client, admin_token):
    """Test creating a user as admin."""
    response = test_client.post(
        "/api/users/",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"username": "newuser", "password": "password", "role": "user"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "newuser"
    
    # Cleanup
    test_client.delete(
        "/api/users/newuser",
        headers={"Authorization": f"Bearer {admin_token}"}
    )

def test_create_duplicate_user(test_client, admin_token):
    """Test creating a user with existing username."""
    response = test_client.post(
        "/api/users/",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"username": "test", "password": "password", "role": "user"}
    )
    assert response.status_code == 400

def test_search_users(test_client, admin_token):
    """Test searching users."""
    response = test_client.get(
        "/api/users/search?q=test",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert any(user["username"] == "test" for user in data)

def test_update_user_password(test_client, admin_token):
    """Test updating user password as admin."""
    # Create a test user
    test_client.post(
        "/api/users/",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"username": "tempuser", "password": "password", "role": "user"}
    )
    
    # Update password
    response = test_client.put(
        "/api/users/tempuser",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"password": "newpassword"}
    )
    assert response.status_code == 200
    
    # Cleanup
    test_client.delete(
        "/api/users/tempuser",
        headers={"Authorization": f"Bearer {admin_token}"}
    )

def test_delete_user(test_client, admin_token):
    """Test deleting a user."""
    # Create a user to delete
    test_client.post(
        "/api/users/",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"username": "todelete", "password": "password", "role": "user"}
    )
    
    # Delete the user
    response = test_client.delete(
        "/api/users/todelete",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200

def test_admin_cannot_delete_self(test_client, admin_token):
    """Test that admin cannot delete themselves."""
    response = test_client.delete(
        "/api/users/admin",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 400
