"""Tests for session service."""
import pytest
from datetime import datetime, timedelta

def test_create_session(test_session_service):
    """Test creating a session."""
    session = test_session_service.create_session("testuser", "dianping")
    assert session.id > 0
    assert session.user_id == "testuser"
    assert session.platform == "dianping"
    assert len(session.messages) == 0

def test_get_session(test_session_service):
    """Test getting a session."""
    session = test_session_service.create_session("testuser", "ctrip")
    
    retrieved = test_session_service.get_session(session.id, "testuser")
    assert retrieved is not None
    assert retrieved.id == session.id
    assert retrieved.platform == "ctrip"

def test_session_ownership(test_session_service):
    """Test that sessions are isolated by user."""
    session = test_session_service.create_session("user1", "dianping")
    
    # Different user should not be able to access
    retrieved = test_session_service.get_session(session.id, "user2")
    assert retrieved is None

def test_list_user_sessions(test_session_service):
    """Test listing user sessions."""
    test_session_service.create_session("testuser", "dianping")
    test_session_service.create_session("testuser", "ctrip")
    
    sessions = test_session_service.list_user_sessions("testuser")
    assert len(sessions) >= 2

def test_add_message(test_session_service):
    """Test adding messages to a session."""
    session = test_session_service.create_session("testuser", "jd")
    
    updated = test_session_service.add_message(
        session.id,
        "testuser",
        "user",
        "Test message"
    )
    
    assert updated is not None
    assert len(updated.messages) == 1
    assert updated.messages[0].role == "user"
    assert updated.messages[0].content == "Test message"

def test_update_title(test_session_service):
    """Test updating session title."""
    session = test_session_service.create_session("testuser", "dianping")
    
    updated = test_session_service.update_title(session.id, "testuser", "New Title")
    assert updated is not None
    assert updated.title == "New Title"
    assert updated.title_generated is True

def test_delete_session(test_session_service):
    """Test deleting a session."""
    session = test_session_service.create_session("testuser", "ctrip")
    
    success = test_session_service.delete_session(session.id, "testuser")
    assert success is True
    
    # Verify it's deleted
    retrieved = test_session_service.get_session(session.id, "testuser")
    assert retrieved is None

def test_cleanup_old_sessions(test_session_service):
    """Test cleaning up old sessions."""
    # Create sessions with different ages
    session1 = test_session_service.create_session("testuser", "dianping")
    session2 = test_session_service.create_session("testuser", "ctrip")
    
    # Manually set one session to be old
    old_session = test_session_service.get_session(session1.id, "testuser")
    old_session.updated_at = datetime.utcnow() - timedelta(days=8)
    test_session_service._save_session(old_session)
    
    # Run cleanup
    deleted_count = test_session_service.cleanup_old_sessions(max_age_days=7)
    
    # Old session should be deleted
    assert test_session_service.get_session(session1.id, "testuser") is None
    # New session should still exist
    assert test_session_service.get_session(session2.id, "testuser") is not None

def test_get_uploads_dir(test_session_service):
    """Test getting uploads directory for a session."""
    session = test_session_service.create_session("testuser", "dianping")
    
    uploads_dir = test_session_service.get_uploads_dir(session.id)
    assert uploads_dir.exists()
    assert uploads_dir.is_dir()
