"""Tests for prompt management endpoints."""
import pytest

def test_list_prompts(client, admin_headers):
    """Test listing all prompts."""
    response = client.get("/api/prompts/", headers=admin_headers)
    assert response.status_code == 200
    assert len(response.json()) >= 2

def test_get_prompt(client, admin_headers):
    """Test getting prompt details."""
    list_res = client.get("/api/prompts/", headers=admin_headers)
    prompt_id = list_res.json()[0]["id"]
    
    response = client.get(f"/api/prompts/{prompt_id}", headers=admin_headers)
    assert response.status_code == 200
    assert response.json()["id"] == prompt_id

def test_update_prompt(client, admin_headers):
    """Test updating a prompt."""
    list_res = client.get("/api/prompts/", headers=admin_headers)
    prompt_id = list_res.json()[0]["id"]
    
    response = client.put(f"/api/prompts/{prompt_id}", 
                         json={"content": "Updated prompt content"}, 
                         headers=admin_headers)
    assert response.status_code == 200
    assert response.json()["content"] == "Updated prompt content"

def test_get_prompt_versions(client, admin_headers):
    """Test getting prompt version history."""
    list_res = client.get("/api/prompts/", headers=admin_headers)
    prompt_id = list_res.json()[0]["id"]
    
    # Update prompt to create a version
    client.put(f"/api/prompts/{prompt_id}", json={"content": "New content"}, headers=admin_headers)
    
    response = client.get(f"/api/prompts/{prompt_id}/versions", headers=admin_headers)
    assert response.status_code == 200

def test_rollback_prompt(client, admin_headers):
    """Test rolling back prompt to previous version."""
    list_res = client.get("/api/prompts/", headers=admin_headers)
    prompt_id = list_res.json()[0]["id"]
    
    # Update prompt to create a version
    client.put(f"/api/prompts/{prompt_id}", json={"content": "New content"}, headers=admin_headers)
    
    # Get versions
    versions_res = client.get(f"/api/prompts/{prompt_id}/versions", headers=admin_headers)
    versions = versions_res.json()
    
    if len(versions) > 0:
        version_id = versions[0]["id"]
        response = client.post(f"/api/prompts/{prompt_id}/rollback/{version_id}", headers=admin_headers)
        assert response.status_code == 200
