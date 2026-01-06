"""Tests for database operations."""
import pytest
from app.models import UserRole
from app.core.security import get_password_hash

def test_create_and_get_user(test_db):
    """Test creating and retrieving a user."""
    password_hash = get_password_hash("password")
    user = test_db.create_user("testuser", password_hash, UserRole.USER)
    
    assert user.username == "testuser"
    assert user.role == UserRole.USER
    
    retrieved_user = test_db.get_user("testuser")
    assert retrieved_user is not None
    assert retrieved_user.username == "testuser"

def test_get_nonexistent_user(test_db):
    """Test getting a non-existent user."""
    user = test_db.get_user("nonexistent")
    assert user is None

def test_update_user_password(test_db):
    """Test updating user password."""
    password_hash = get_password_hash("password")
    user = test_db.create_user("updatetest", password_hash, UserRole.USER)
    
    new_password_hash = get_password_hash("newpassword")
    test_db.update_user("updatetest", password_hash=new_password_hash)
    
    updated_user = test_db.get_user("updatetest")
    assert updated_user.password_hash == new_password_hash

def test_update_user_role(test_db):
    """Test updating user role."""
    password_hash = get_password_hash("password")
    user = test_db.create_user("roletest", password_hash, UserRole.USER)
    
    test_db.update_user("roletest", role=UserRole.ADMIN)
    
    updated_user = test_db.get_user("roletest")
    assert updated_user.role == UserRole.ADMIN

def test_delete_user(test_db):
    """Test deleting a user."""
    password_hash = get_password_hash("password")
    user = test_db.create_user("deletetest", password_hash, UserRole.USER)
    
    test_db.delete_user("deletetest")
    
    deleted_user = test_db.get_user("deletetest")
    assert deleted_user is None

def test_list_users(test_db):
    """Test listing all users."""
    users = test_db.list_users()
    assert isinstance(users, list)
    assert len(users) >= 2  # Default users

def test_search_users(test_db):
    """Test searching users."""
    password_hash = get_password_hash("password")
    test_db.create_user("searchtest1", password_hash, UserRole.USER)
    test_db.create_user("searchtest2", password_hash, UserRole.USER)
    
    results = test_db.search_users("searchtest")
    assert len(results) >= 2
    assert all("searchtest" in user.username for user in results)

def test_prompt_templates(test_db):
    """Test prompt template operations."""
    # Get default template
    template = test_db.get_prompt_template("dianping", "title")
    assert template is not None
    assert template.platform == "dianping"
    assert template.type == "title"
    
    # Create new version
    new_template = test_db.create_prompt_template(
        "dianping",
        "title",
        "Updated template content",
        "testuser"
    )
    assert new_template.content == "Updated template content"
    assert new_template.created_by == "testuser"
    
    # Get latest (should be the new one)
    latest = test_db.get_prompt_template("dianping", "title")
    assert latest.id == new_template.id
    assert latest.content == "Updated template content"

def test_prompt_template_history(test_db):
    """Test prompt template version history."""
    # Create multiple versions
    test_db.create_prompt_template("ctrip", "comment", "Version 1", "user1")
    test_db.create_prompt_template("ctrip", "comment", "Version 2", "user2")
    test_db.create_prompt_template("ctrip", "comment", "Version 3", "user3")
    
    # Get history
    history = test_db.list_prompt_template_history("ctrip", "comment")
    assert len(history) >= 3
    
    # Should be ordered by created_at descending
    assert history[0].content == "Version 3"

def test_login_log(test_db):
    """Test creating login logs."""
    test_db.create_login_log("testuser", "192.168.1.1", success=True)
    test_db.create_login_log("testuser", "192.168.1.1", success=False)
    
    # No assertion needed, just verify no exception
