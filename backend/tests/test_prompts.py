import pytest


def test_list_prompts(client, auth_headers_admin):
    """Test listing all prompt templates"""
    response = client.get("/api/prompts/list", headers=auth_headers_admin)
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 8  # Should have at least 8 default templates


def test_list_prompts_as_user(client, auth_headers_user):
    """Test listing prompts as regular user (should fail)"""
    response = client.get("/api/prompts/list", headers=auth_headers_user)
    assert response.status_code == 403


def test_get_prompt(client, auth_headers_admin):
    """Test getting a specific prompt template"""
    response = client.get(
        "/api/prompts/dianping_food/comment",
        headers=auth_headers_admin
    )
    assert response.status_code == 200
    data = response.json()
    assert data["platform"] == "dianping_food"
    assert data["prompt_type"] == "comment"
    assert "content" in data


def test_get_nonexistent_prompt(client, auth_headers_admin):
    """Test getting non-existent prompt"""
    response = client.get(
        "/api/prompts/nonexistent/comment",
        headers=auth_headers_admin
    )
    assert response.status_code == 404


def test_update_prompt(client, auth_headers_admin):
    """Test updating a prompt template"""
    # Get original prompt
    response = client.get(
        "/api/prompts/dianping_food/title",
        headers=auth_headers_admin
    )
    assert response.status_code == 200
    original_content = response.json()["content"]
    
    # Update prompt
    new_content = "Updated test prompt: {images} {description}"
    response = client.put(
        "/api/prompts/dianping_food/title",
        headers=auth_headers_admin,
        json={"content": new_content}
    )
    assert response.status_code == 200
    
    # Verify update
    response = client.get(
        "/api/prompts/dianping_food/title",
        headers=auth_headers_admin
    )
    assert response.status_code == 200
    assert response.json()["content"] == new_content
    
    # Restore original
    response = client.put(
        "/api/prompts/dianping_food/title",
        headers=auth_headers_admin,
        json={"content": original_content}
    )
    assert response.status_code == 200


def test_update_prompt_as_user(client, auth_headers_user):
    """Test updating prompt as regular user (should fail)"""
    response = client.put(
        "/api/prompts/dianping_food/title",
        headers=auth_headers_user,
        json={"content": "Test"}
    )
    assert response.status_code == 403


def test_get_prompt_versions(client, auth_headers_admin):
    """Test getting prompt version history"""
    response = client.get(
        "/api/prompts/dianping_food/comment/versions",
        headers=auth_headers_admin
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1  # Should have at least the initial version


def test_rollback_prompt(client, auth_headers_admin):
    """Test rolling back to a previous version"""
    # Get current prompt
    response = client.get(
        "/api/prompts/ctrip/title",
        headers=auth_headers_admin
    )
    assert response.status_code == 200
    original_content = response.json()["content"]
    
    # Update prompt
    response = client.put(
        "/api/prompts/ctrip/title",
        headers=auth_headers_admin,
        json={"content": "Temporary update"}
    )
    assert response.status_code == 200
    
    # Get versions
    response = client.get(
        "/api/prompts/ctrip/title/versions",
        headers=auth_headers_admin
    )
    assert response.status_code == 200
    versions = response.json()
    
    # Find original version
    original_version = None
    for v in versions:
        if v["content"] == original_content:
            original_version = v
            break
    
    assert original_version is not None
    
    # Rollback to original
    response = client.post(
        f"/api/prompts/rollback/{original_version['id']}",
        headers=auth_headers_admin
    )
    assert response.status_code == 200
    
    # Verify rollback
    response = client.get(
        "/api/prompts/ctrip/title",
        headers=auth_headers_admin
    )
    assert response.status_code == 200
    assert response.json()["content"] == original_content


def test_rollback_nonexistent_version(client, auth_headers_admin):
    """Test rolling back to non-existent version"""
    response = client.post(
        "/api/prompts/rollback/99999",
        headers=auth_headers_admin
    )
    assert response.status_code == 500
