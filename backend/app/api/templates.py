"""Prompt template management API routes."""
import logging
from typing import List
from fastapi import APIRouter, HTTPException, status, Depends, Query
from app.models import (
    User, PromptTemplateResponse, PromptTemplateUpdate
)
from app.services.database import db
from app.api.dependencies import get_current_admin_user

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/", response_model=PromptTemplateResponse)
async def get_prompt_template(
    platform: str = Query(..., description="Platform ID"),
    type: str = Query(..., description="Template type (title or comment)"),
    admin_user: User = Depends(get_current_admin_user)
):
    """Get the current prompt template for a platform and type."""
    template = db.get_prompt_template(platform, type)
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    return PromptTemplateResponse(
        id=template.id,
        platform=template.platform,
        type=template.type,
        content=template.content,
        created_by=template.created_by,
        created_at=template.created_at
    )

@router.put("/", response_model=PromptTemplateResponse)
async def update_prompt_template(
    platform: str = Query(..., description="Platform ID"),
    type: str = Query(..., description="Template type (title or comment)"),
    template_data: PromptTemplateUpdate = None,
    admin_user: User = Depends(get_current_admin_user)
):
    """Update a prompt template (creates a new version)."""
    # Create new version
    template = db.create_prompt_template(
        platform,
        type,
        template_data.content,
        admin_user.username
    )
    
    logger.info(f"Prompt template updated: {platform}/{type} by {admin_user.username}")
    
    return PromptTemplateResponse(
        id=template.id,
        platform=template.platform,
        type=template.type,
        content=template.content,
        created_by=template.created_by,
        created_at=template.created_at
    )

@router.get("/history", response_model=List[PromptTemplateResponse])
async def get_template_history(
    platform: str = Query(..., description="Platform ID"),
    type: str = Query(..., description="Template type (title or comment)"),
    admin_user: User = Depends(get_current_admin_user)
):
    """Get the version history of a prompt template."""
    templates = db.list_prompt_template_history(platform, type)
    return [
        PromptTemplateResponse(
            id=template.id,
            platform=template.platform,
            type=template.type,
            content=template.content,
            created_by=template.created_by,
            created_at=template.created_at
        )
        for template in templates
    ]

@router.post("/rollback/{template_id}", response_model=PromptTemplateResponse)
async def rollback_template(
    template_id: int,
    admin_user: User = Depends(get_current_admin_user)
):
    """Rollback to a previous version of a prompt template."""
    # Get the template to rollback to
    old_template = db.get_prompt_template_by_id(template_id)
    if not old_template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template version not found"
        )
    
    # Create new version with old content
    template = db.create_prompt_template(
        old_template.platform,
        old_template.type,
        old_template.content,
        admin_user.username
    )
    
    logger.info(f"Prompt template rolled back: {old_template.platform}/{old_template.type} to version {template_id} by {admin_user.username}")
    
    return PromptTemplateResponse(
        id=template.id,
        platform=template.platform,
        type=template.type,
        content=template.content,
        created_by=template.created_by,
        created_at=template.created_at
    )
