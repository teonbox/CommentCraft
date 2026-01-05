from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from app.models.schemas import PromptTemplate, PromptTemplateUpdate, PromptTemplateVersion
from app.models.database import db
from app.utils.auth import get_current_admin
from app.logger import logger

router = APIRouter()


@router.get("/list", response_model=List[PromptTemplate])
async def list_prompts(current_admin: dict = Depends(get_current_admin)):
    """List all prompt templates (admin only)"""
    prompts = db.get_all_prompt_templates()
    return [PromptTemplate(**p) for p in prompts]


@router.get("/{platform}/{prompt_type}", response_model=PromptTemplate)
async def get_prompt(
    platform: str,
    prompt_type: str,
    current_admin: dict = Depends(get_current_admin)
):
    """Get a specific prompt template (admin only)"""
    prompt = db.get_prompt_template(platform, prompt_type)
    
    if not prompt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prompt template not found"
        )
    
    return PromptTemplate(**prompt)


@router.put("/{platform}/{prompt_type}")
async def update_prompt(
    platform: str,
    prompt_type: str,
    prompt_data: PromptTemplateUpdate,
    current_admin: dict = Depends(get_current_admin)
):
    """Update prompt template (admin only)"""
    if db.update_prompt_template(platform, prompt_type, prompt_data.content, current_admin["username"]):
        logger.info(f"Prompt template updated: {platform}/{prompt_type} by {current_admin['username']}")
        return {"message": "Prompt template updated successfully"}
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update prompt template"
        )


@router.get("/{platform}/{prompt_type}/versions", response_model=List[PromptTemplateVersion])
async def get_prompt_versions(
    platform: str,
    prompt_type: str,
    current_admin: dict = Depends(get_current_admin)
):
    """Get version history of a prompt template (admin only)"""
    versions = db.get_prompt_versions(platform, prompt_type)
    return [PromptTemplateVersion(**v) for v in versions]


@router.post("/rollback/{version_id}")
async def rollback_prompt(
    version_id: int,
    current_admin: dict = Depends(get_current_admin)
):
    """Rollback to a specific version (admin only)"""
    if db.rollback_prompt_version(version_id, current_admin["username"]):
        logger.info(f"Prompt template rolled back to version {version_id} by {current_admin['username']}")
        return {"message": "Prompt template rolled back successfully"}
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to rollback prompt template"
        )
