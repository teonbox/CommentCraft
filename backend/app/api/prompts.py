"""
Prompt management API routes.
"""
import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query

from app.core.security import get_current_admin
from app.models.schemas import (
    PromptResponse,
    PromptUpdate,
    PromptHistoryListResponse,
    MessageResponseModel
)
from app.services.prompt_service import prompt_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/prompts", tags=["prompts"])


@router.get("", response_model=List[PromptResponse])
async def list_prompts(current_user: dict = Depends(get_current_admin)):
    """
    List all active prompts (admin only).
    
    Args:
        current_user: Current authenticated admin user
        
    Returns:
        List of active prompts
    """
    prompts = prompt_service.list_prompts()
    logger.info(f"Listed {len(prompts)} active prompts")
    
    return prompts


@router.get("/{platform}/{prompt_type}", response_model=PromptResponse)
async def get_prompt(
    platform: str,
    prompt_type: str,
    current_user: dict = Depends(get_current_admin)
):
    """
    Get active prompt for platform and type (admin only).
    
    Args:
        platform: Platform name
        prompt_type: Prompt type
        current_user: Current authenticated admin user
        
    Returns:
        Active prompt
    """
    # Validate platform
    if platform not in ['dianping', 'ctrip', 'jd-taobao']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的平台"
        )
    
    # Validate prompt type
    if prompt_type not in ['title', 'comment']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的提示词类型"
        )
    
    prompt = prompt_service.get_active_prompt(platform, prompt_type)
    
    if not prompt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="提示词不存在"
        )
    
    return PromptResponse(
        id=prompt['id'],
        platform=prompt['platform'],
        prompt_type=prompt['prompt_type'],
        content=prompt['content'],
        version=prompt['version'],
        created_at=prompt['created_at'],
        created_by=prompt['created_by'],
        is_active=bool(prompt['is_active'])
    )


@router.put("/{platform}/{prompt_type}", response_model=PromptResponse)
async def update_prompt(
    platform: str,
    prompt_type: str,
    prompt_data: PromptUpdate,
    current_user: dict = Depends(get_current_admin)
):
    """
    Update prompt (creates new version) (admin only).
    
    Args:
        platform: Platform name
        prompt_type: Prompt type
        prompt_data: Prompt update data
        current_user: Current authenticated admin user
        
    Returns:
        Updated prompt
    """
    # Validate platform
    if platform not in ['dianping', 'ctrip', 'jd-taobao']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的平台"
        )
    
    # Validate prompt type
    if prompt_type not in ['title', 'comment']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的提示词类型"
        )
    
    # Update prompt
    user_id = current_user.get('user_id')
    prompt_id = prompt_service.update_prompt(
        platform,
        prompt_type,
        prompt_data.content,
        user_id
    )
    
    # Get updated prompt
    prompt = prompt_service.get_active_prompt(platform, prompt_type)
    
    logger.info(f"Updated prompt {platform}/{prompt_type} by user ID: {user_id}")
    
    return PromptResponse(
        id=prompt['id'],
        platform=prompt['platform'],
        prompt_type=prompt['prompt_type'],
        content=prompt['content'],
        version=prompt['version'],
        created_at=prompt['created_at'],
        created_by=prompt['created_by'],
        is_active=bool(prompt['is_active'])
    )


@router.get("/{platform}/{prompt_type}/history", response_model=PromptHistoryListResponse)
async def get_prompt_history(
    platform: str,
    prompt_type: str,
    current_user: dict = Depends(get_current_admin)
):
    """
    Get prompt version history (admin only).
    
    Args:
        platform: Platform name
        prompt_type: Prompt type
        current_user: Current authenticated admin user
        
    Returns:
        Prompt version history
    """
    # Validate platform
    if platform not in ['dianping', 'ctrip', 'jd-taobao']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的平台"
        )
    
    # Validate prompt type
    if prompt_type not in ['title', 'comment']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的提示词类型"
        )
    
    history = prompt_service.get_prompt_history(platform, prompt_type)
    
    logger.info(f"Retrieved {len(history)} history items for {platform}/{prompt_type}")
    
    return PromptHistoryListResponse(history=history)


@router.post("/rollback/{prompt_id}", response_model=MessageResponseModel)
async def rollback_prompt(
    prompt_id: int,
    current_user: dict = Depends(get_current_admin)
):
    """
    Rollback to a previous prompt version (admin only).
    
    Args:
        prompt_id: Prompt ID to rollback to
        current_user: Current authenticated admin user
        
    Returns:
        Success message
    """
    try:
        user_id = current_user.get('user_id')
        prompt_service.rollback_prompt(prompt_id, user_id)
        
        logger.info(f"Rolled back prompt ID: {prompt_id} by user ID: {user_id}")
        
        return MessageResponseModel(message="提示词回滚成功")
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
