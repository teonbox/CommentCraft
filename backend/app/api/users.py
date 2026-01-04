"""
User management API routes.
"""
import logging
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlite3 import IntegrityError

from app.core.security import get_current_admin
from app.models.schemas import (
    UserCreate,
    UserUpdate,
    UserResponse,
    MessageResponseModel
)
from app.services.user_service import user_service
from app.services.session_service import session_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/users", tags=["users"])


@router.get("", response_model=List[UserResponse])
async def list_users(
    search: Optional[str] = Query(None, description="Search by username"),
    current_user: dict = Depends(get_current_admin)
):
    """
    List all users (admin only).
    
    Args:
        search: Optional search term
        current_user: Current authenticated admin user
        
    Returns:
        List of users
    """
    users = user_service.list_users(search)
    logger.info(f"Listed {len(users)} users (search: {search})")
    
    return users


@router.post("", response_model=UserResponse)
async def create_user(
    user_data: UserCreate,
    current_user: dict = Depends(get_current_admin)
):
    """
    Create a new user (admin only).
    
    Args:
        user_data: User creation data
        current_user: Current authenticated admin user
        
    Returns:
        Created user
    """
    try:
        user_id = user_service.create_user(user_data)
        user = user_service.get_user_by_id(user_id)
        
        logger.info(f"User created: {user_data.username} by admin: {current_user.get('sub')}")
        
        return UserResponse(
            id=user['id'],
            username=user['username'],
            role=user['role'],
            created_at=user['created_at'],
            last_login=user['last_login']
        )
        
    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    current_user: dict = Depends(get_current_admin)
):
    """
    Update user (admin only).
    
    Args:
        user_id: User ID to update
        user_data: User update data
        current_user: Current authenticated admin user
        
    Returns:
        Updated user
    """
    # Check if user exists
    user = user_service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    # Update user
    user_service.update_user(user_id, user_data)
    
    # Get updated user
    user = user_service.get_user_by_id(user_id)
    
    logger.info(f"User updated: ID {user_id} by admin: {current_user.get('sub')}")
    
    return UserResponse(
        id=user['id'],
        username=user['username'],
        role=user['role'],
        created_at=user['created_at'],
        last_login=user['last_login']
    )


@router.delete("/{user_id}", response_model=MessageResponseModel)
async def delete_user(
    user_id: int,
    current_user: dict = Depends(get_current_admin)
):
    """
    Delete user and all associated data (admin only).
    
    Args:
        user_id: User ID to delete
        current_user: Current authenticated admin user
        
    Returns:
        Success message
    """
    # Check if user exists
    user = user_service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    # Prevent deleting self
    if user_id == current_user.get('user_id'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能删除当前登录用户"
        )
    
    # Get user's sessions and delete them (including files)
    sessions = session_service.list_user_sessions(user_id)
    for session in sessions:
        session_service.delete_session(session.id)
    
    # Delete user
    user_service.delete_user(user_id)
    
    logger.info(f"User deleted: ID {user_id} by admin: {current_user.get('sub')}")
    
    return MessageResponseModel(message="用户删除成功")
