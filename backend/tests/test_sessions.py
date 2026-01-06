"""Tests for session management."""
import pytest

def test_list_platforms(test_client, user_token):
    """Test listing available platforms."""
    response = test_client.get(
        "/api/platforms/",
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 3
    platform_ids = [p["id"] for p in data]
    assert "dianping" in platform_ids
    assert "ctrip" in platform_ids
    assert "jd" in platform_ids

def test_create_session(test_client, user_token):
    """Test creating a new session."""
    response = test_client.post(
        "/api/sessions/",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"platform": "dianping"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert data["platform"] == "dianping"
    assert "title" in data
    
    # Cleanup
    session_id = data["id"]
    test_client.delete(
        f"/api/sessions/{session_id}",
        headers={"Authorization": f"Bearer {user_token}"}
    )

def test_create_session_invalid_platform(test_client, user_token):
    """Test creating session with invalid platform."""
    response = test_client.post(
        "/api/sessions/",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"platform": "invalid"}
    )
    assert response.status_code == 400

def test_list_sessions(test_client, user_token):
    """Test listing user sessions."""
    # Create a session
    create_response = test_client.post(
        "/api/sessions/",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"platform": "dianping"}
    )
    session_id = create_response.json()["id"]
    
    # List sessions
    response = test_client.get(
        "/api/sessions/",
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert any(s["id"] == session_id for s in data)
    
    # Cleanup
    test_client.delete(
        f"/api/sessions/{session_id}",
        headers={"Authorization": f"Bearer {user_token}"}
    )

def test_get_session(test_client, user_token):
    """Test getting a specific session."""
    # Create a session
    create_response = test_client.post(
        "/api/sessions/",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"platform": "ctrip"}
    )
    session_id = create_response.json()["id"]
    
    # Get the session
    response = test_client.get(
        f"/api/sessions/{session_id}",
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == session_id
    assert data["platform"] == "ctrip"
    assert "messages" in data
    
    # Cleanup
    test_client.delete(
        f"/api/sessions/{session_id}",
        headers={"Authorization": f"Bearer {user_token}"}
    )

def test_get_nonexistent_session(test_client, user_token):
    """Test getting a non-existent session."""
    response = test_client.get(
        "/api/sessions/99999",
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert response.status_code == 404

def test_delete_session(test_client, user_token):
    """Test deleting a session."""
    # Create a session
    create_response = test_client.post(
        "/api/sessions/",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"platform": "jd"}
    )
    session_id = create_response.json()["id"]
    
    # Delete the session
    response = test_client.delete(
        f"/api/sessions/{session_id}",
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert response.status_code == 200
    
    # Verify it's deleted
    get_response = test_client.get(
        f"/api/sessions/{session_id}",
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert get_response.status_code == 404

def test_session_isolation(test_client, user_token, admin_token):
    """Test that sessions are isolated between users."""
    # Create a session as user
    create_response = test_client.post(
        "/api/sessions/",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"platform": "dianping"}
    )
    session_id = create_response.json()["id"]
    
    # Try to access as admin (should fail - different user)
    response = test_client.get(
        f"/api/sessions/{session_id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 404
    
    # Cleanup
    test_client.delete(
        f"/api/sessions/{session_id}",
        headers={"Authorization": f"Bearer {user_token}"}
    )
