import pytest


def test_get_current_user(client, auth_headers_user):
    """Test getting current user info"""
    response = client.get("/api/users/me", headers=auth_headers_user)
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "test"
    assert data["role"] == "user"


def test_get_current_user_unauthorized(client):
    """Test getting current user without token"""
    response = client.get("/api/users/me")
    assert response.status_code == 403


def test_change_password_success(client, auth_headers_user):
    """Test changing password"""
    # Change password
    response = client.post(
        "/api/users/change-password",
        headers=auth_headers_user,
        json={"old_password": "test", "new_password": "newpass"}
    )
    assert response.status_code == 200
    
    # Login with new password
    response = client.post(
        "/api/auth/login",
        json={"username": "test", "password": "newpass", "remember_me": False}
    )
    assert response.status_code == 200
    
    # Change back to original password
    new_token = response.json()["access_token"]
    response = client.post(
        "/api/users/change-password",
        headers={"Authorization": f"Bearer {new_token}"},
        json={"old_password": "newpass", "new_password": "test"}
    )
    assert response.status_code == 200


def test_change_password_wrong_old_password(client, auth_headers_user):
    """Test changing password with wrong old password"""
    response = client.post(
        "/api/users/change-password",
        headers=auth_headers_user,
        json={"old_password": "wrong", "new_password": "newpass"}
    )
    assert response.status_code == 400


def test_list_users_as_admin(client, auth_headers_admin):
    """Test listing users as admin"""
    response = client.get("/api/users/list", headers=auth_headers_admin)
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 2
    usernames = [u["username"] for u in data]
    assert "test" in usernames
    assert "admin" in usernames


def test_list_users_as_user(client, auth_headers_user):
    """Test listing users as regular user (should fail)"""
    response = client.get("/api/users/list", headers=auth_headers_user)
    assert response.status_code == 403


def test_search_users(client, auth_headers_admin):
    """Test searching users"""
    response = client.get("/api/users/search?query=test", headers=auth_headers_admin)
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert data[0]["username"] == "test"


def test_create_user_as_admin(client, auth_headers_admin):
    """Test creating a user as admin"""
    response = client.post(
        "/api/users/create",
        headers=auth_headers_admin,
        json={"username": "newuser", "password": "password", "role": "user"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "newuser"
    
    # Cleanup: delete the user
    user_id = data["id"]
    client.delete(f"/api/users/{user_id}", headers=auth_headers_admin)


def test_create_duplicate_user(client, auth_headers_admin):
    """Test creating duplicate user"""
    response = client.post(
        "/api/users/create",
        headers=auth_headers_admin,
        json={"username": "test", "password": "password", "role": "user"}
    )
    assert response.status_code == 400


def test_create_user_as_user(client, auth_headers_user):
    """Test creating user as regular user (should fail)"""
    response = client.post(
        "/api/users/create",
        headers=auth_headers_user,
        json={"username": "newuser", "password": "password", "role": "user"}
    )
    assert response.status_code == 403


def test_update_user_password(client, auth_headers_admin):
    """Test updating user password as admin"""
    # Create test user
    response = client.post(
        "/api/users/create",
        headers=auth_headers_admin,
        json={"username": "tempuser", "password": "oldpass", "role": "user"}
    )
    assert response.status_code == 200
    user_id = response.json()["id"]
    
    # Update password
    response = client.put(
        f"/api/users/{user_id}",
        headers=auth_headers_admin,
        json={"password": "newpass"}
    )
    assert response.status_code == 200
    
    # Test login with new password
    response = client.post(
        "/api/auth/login",
        json={"username": "tempuser", "password": "newpass", "remember_me": False}
    )
    assert response.status_code == 200
    
    # Cleanup
    client.delete(f"/api/users/{user_id}", headers=auth_headers_admin)


def test_update_user_role(client, auth_headers_admin):
    """Test updating user role"""
    # Create test user
    response = client.post(
        "/api/users/create",
        headers=auth_headers_admin,
        json={"username": "tempuser2", "password": "password", "role": "user"}
    )
    assert response.status_code == 200
    user_id = response.json()["id"]
    
    # Update role to admin
    response = client.put(
        f"/api/users/{user_id}",
        headers=auth_headers_admin,
        json={"role": "admin"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["role"] == "admin"
    
    # Cleanup
    client.delete(f"/api/users/{user_id}", headers=auth_headers_admin)


def test_delete_user(client, auth_headers_admin):
    """Test deleting a user"""
    # Create test user
    response = client.post(
        "/api/users/create",
        headers=auth_headers_admin,
        json={"username": "tempuser3", "password": "password", "role": "user"}
    )
    assert response.status_code == 200
    user_id = response.json()["id"]
    
    # Delete user
    response = client.delete(f"/api/users/{user_id}", headers=auth_headers_admin)
    assert response.status_code == 200
    
    # Verify user is deleted
    response = client.post(
        "/api/auth/login",
        json={"username": "tempuser3", "password": "password", "remember_me": False}
    )
    assert response.status_code == 401


def test_delete_nonexistent_user(client, auth_headers_admin):
    """Test deleting non-existent user"""
    response = client.delete("/api/users/99999", headers=auth_headers_admin)
    assert response.status_code == 404


def test_update_nonexistent_user(client, auth_headers_admin):
    """Test updating non-existent user"""
    response = client.put(
        "/api/users/99999",
        headers=auth_headers_admin,
        json={"password": "newpass"}
    )
    assert response.status_code == 404
