"""Tests for session management endpoints."""
import pytest

def test_create_session(client, auth_headers):
    """Test creating a new session."""
    response = client.post("/api/sessions/", 
                          json={"platform": "dianping"}, 
                          headers=auth_headers)
    assert response.status_code == 201
    assert response.json()["platform"] == "dianping"

def test_create_session_invalid_platform(client, auth_headers):
    """Test creating session with invalid platform."""
    response = client.post("/api/sessions/", 
                          json={"platform": "invalid"}, 
                          headers=auth_headers)
    assert response.status_code == 422

def test_list_sessions(client, auth_headers):
    """Test listing user sessions."""
    # Create a session first
    client.post("/api/sessions/", json={"platform": "dianping"}, headers=auth_headers)
    
    response = client.get("/api/sessions/", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.json()) >= 1

def test_get_session(client, auth_headers):
    """Test getting session details."""
    create_res = client.post("/api/sessions/", json={"platform": "dianping"}, headers=auth_headers)
    session_id = create_res.json()["id"]
    
    response = client.get(f"/api/sessions/{session_id}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["id"] == session_id

def test_delete_session(client, auth_headers):
    """Test deleting a session."""
    create_res = client.post("/api/sessions/", json={"platform": "dianping"}, headers=auth_headers)
    session_id = create_res.json()["id"]
    
    response = client.delete(f"/api/sessions/{session_id}", headers=auth_headers)
    assert response.status_code == 200

def test_cleanup_sessions(client, auth_headers):
    """Test manual session cleanup."""
    response = client.post("/api/sessions/cleanup", headers=auth_headers)
    assert response.status_code == 200
    assert "message" in response.json()
