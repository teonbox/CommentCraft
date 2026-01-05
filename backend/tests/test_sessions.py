import pytest
import io


def test_create_session(client, auth_headers_user):
    """Test creating a session"""
    response = client.post(
        "/api/sessions/create",
        headers=auth_headers_user,
        json={"platform": "dianping_food"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["platform"] == "dianping_food"
    assert "id" in data
    assert "title" in data
    
    # Cleanup
    session_id = data["id"]
    client.delete(f"/api/sessions/{session_id}", headers=auth_headers_user)


def test_list_sessions(client, auth_headers_user):
    """Test listing sessions"""
    # Create a session first
    response = client.post(
        "/api/sessions/create",
        headers=auth_headers_user,
        json={"platform": "ctrip"}
    )
    assert response.status_code == 200
    session_id = response.json()["id"]
    
    # List sessions
    response = client.get("/api/sessions/list", headers=auth_headers_user)
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    
    # Cleanup
    client.delete(f"/api/sessions/{session_id}", headers=auth_headers_user)


def test_get_session(client, auth_headers_user):
    """Test getting session details"""
    # Create a session
    response = client.post(
        "/api/sessions/create",
        headers=auth_headers_user,
        json={"platform": "jd_taobao"}
    )
    assert response.status_code == 200
    session_id = response.json()["id"]
    
    # Get session details
    response = client.get(f"/api/sessions/{session_id}", headers=auth_headers_user)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == session_id
    assert data["platform"] == "jd_taobao"
    assert "messages" in data
    
    # Cleanup
    client.delete(f"/api/sessions/{session_id}", headers=auth_headers_user)


def test_get_nonexistent_session(client, auth_headers_user):
    """Test getting non-existent session"""
    response = client.get("/api/sessions/99999", headers=auth_headers_user)
    assert response.status_code == 404


def test_delete_session(client, auth_headers_user):
    """Test deleting a session"""
    # Create a session
    response = client.post(
        "/api/sessions/create",
        headers=auth_headers_user,
        json={"platform": "dianping_hotel"}
    )
    assert response.status_code == 200
    session_id = response.json()["id"]
    
    # Delete session
    response = client.delete(f"/api/sessions/{session_id}", headers=auth_headers_user)
    assert response.status_code == 200
    
    # Verify session is deleted
    response = client.get(f"/api/sessions/{session_id}", headers=auth_headers_user)
    assert response.status_code == 404


def test_upload_images(client, auth_headers_user):
    """Test uploading images to session"""
    # Create a session
    response = client.post(
        "/api/sessions/create",
        headers=auth_headers_user,
        json={"platform": "dianping_food"}
    )
    assert response.status_code == 200
    session_id = response.json()["id"]
    
    # Create a test image file
    image_data = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82'
    files = [("files", ("test.png", io.BytesIO(image_data), "image/png"))]
    
    # Upload image
    response = client.post(
        f"/api/sessions/upload-images/{session_id}",
        headers=auth_headers_user,
        files=files
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data["uploaded"]) == 1
    assert len(data["failed"]) == 0
    
    # Cleanup
    client.delete(f"/api/sessions/{session_id}", headers=auth_headers_user)


def test_upload_too_many_images(client, auth_headers_user):
    """Test uploading too many images"""
    # Create a session
    response = client.post(
        "/api/sessions/create",
        headers=auth_headers_user,
        json={"platform": "dianping_food"}
    )
    assert response.status_code == 200
    session_id = response.json()["id"]
    
    # Try to upload more than allowed
    image_data = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82'
    files = [(("files", (f"test{i}.png", io.BytesIO(image_data), "image/png"))) for i in range(25)]
    
    response = client.post(
        f"/api/sessions/upload-images/{session_id}",
        headers=auth_headers_user,
        files=files
    )
    assert response.status_code == 400
    
    # Cleanup
    client.delete(f"/api/sessions/{session_id}", headers=auth_headers_user)


def test_session_isolation(client, auth_headers_user, auth_headers_admin):
    """Test that users can't access other users' sessions"""
    # Create session as user
    response = client.post(
        "/api/sessions/create",
        headers=auth_headers_user,
        json={"platform": "ctrip"}
    )
    assert response.status_code == 200
    session_id = response.json()["id"]
    
    # Try to access as admin (should fail - different user)
    response = client.get(f"/api/sessions/{session_id}", headers=auth_headers_admin)
    assert response.status_code == 403
    
    # Cleanup
    client.delete(f"/api/sessions/{session_id}", headers=auth_headers_user)


def test_cleanup_sessions(client, auth_headers_user):
    """Test manual session cleanup"""
    response = client.post("/api/sessions/cleanup", headers=auth_headers_user)
    assert response.status_code == 200
    data = response.json()
    assert "message" in data


def test_session_without_auth(client):
    """Test accessing sessions without authentication"""
    response = client.get("/api/sessions/list")
    assert response.status_code == 403
