"""User management API routes."""
import logging
from typing import List
from fastapi import APIRouter, HTTPException, status, Depends, Query
from app.models import (
    User, UserCreate, UserUpdate, UserResponse, 
    ChangePasswordRequest, UserRole
)
from app.core.security import get_password_hash, verify_password
from app.services.database import db
from app.services.session_service import session_service
from app.api.dependencies import get_current_user, get_current_admin_user

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information."""
    return UserResponse(
        username=current_user.username,
        role=current_user.role,
        created_at=current_user.created_at
    )

@router.post("/change-password")
async def change_password(
    request: ChangePasswordRequest,
    current_user: User = Depends(get_current_user)
):
    """Change current user's password."""
    # Verify old password
    if not verify_password(request.old_password, current_user.password_hash):
        logger.warning(f"Failed password change attempt for user: {current_user.username}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect old password"
        )
    
    # Update password
    new_password_hash = get_password_hash(request.new_password)
    db.update_user(current_user.username, password_hash=new_password_hash)
    logger.info(f"Password changed for user: {current_user.username}")
    
    return {"message": "Password changed successfully"}

@router.get("/", response_model=List[UserResponse])
async def list_users(
    admin_user: User = Depends(get_current_admin_user)
):
    """List all users (admin only)."""
    users = db.list_users()
    return [
        UserResponse(
            username=user.username,
            role=user.role,
            created_at=user.created_at
        )
        for user in users
    ]

@router.get("/search", response_model=List[UserResponse])
async def search_users(
    q: str = Query(..., description="Search query"),
    admin_user: User = Depends(get_current_admin_user)
):
    """Search users by username (admin only)."""
    users = db.search_users(q)
    return [
        UserResponse(
            username=user.username,
            role=user.role,
            created_at=user.created_at
        )
        for user in users
    ]

@router.post("/", response_model=UserResponse)
async def create_user(
    user_data: UserCreate,
    admin_user: User = Depends(get_current_admin_user)
):
    """Create a new user (admin only)."""
    # Check if user already exists
    existing_user = db.get_user(user_data.username)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists"
        )
    
    # Create user
    password_hash = get_password_hash(user_data.password)
    user = db.create_user(user_data.username, password_hash, user_data.role)
    logger.info(f"User created: {user.username} by admin: {admin_user.username}")
    
    return UserResponse(
        username=user.username,
        role=user.role,
        created_at=user.created_at
    )

@router.put("/{username}")
async def update_user(
    username: str,
    user_data: UserUpdate,
    admin_user: User = Depends(get_current_admin_user)
):
    """Update a user (admin only)."""
    # Check if user exists
    user = db.get_user(username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Update user
    password_hash = None
    if user_data.password:
        password_hash = get_password_hash(user_data.password)
    
    db.update_user(username, password_hash=password_hash, role=user_data.role)
    logger.info(f"User updated: {username} by admin: {admin_user.username}")
    
    return {"message": "User updated successfully"}

@router.delete("/{username}")
async def delete_user(
    username: str,
    admin_user: User = Depends(get_current_admin_user)
):
    """Delete a user (admin only)."""
    # Prevent deleting self
    if username == admin_user.username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete yourself"
        )
    
    # Check if user exists
    user = db.get_user(username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Delete user's sessions first
    session_service.delete_user_sessions(username)
    
    # Delete user
    db.delete_user(username)
    logger.info(f"User deleted: {username} by admin: {admin_user.username}")
    
    return {"message": "User deleted successfully"}
