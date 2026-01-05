from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from app.models.schemas import User, UserCreate, UserUpdate, UserPasswordChange
from app.models.database import db
from app.utils.auth import get_current_user, get_current_admin
from app.services.session_service import session_service
from app.logger import logger

router = APIRouter()


@router.get("/me", response_model=User)
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """Get current user information"""
    return User(
        id=current_user["id"],
        username=current_user["username"],
        role=current_user["role"],
        created_at=current_user["created_at"]
    )


@router.post("/change-password")
async def change_password(
    password_data: UserPasswordChange,
    current_user: dict = Depends(get_current_user)
):
    """Change current user's password"""
    # Verify old password
    if not db.verify_password(password_data.old_password, current_user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect old password"
        )
    
    # Update password
    if db.update_user_password(current_user["id"], password_data.new_password):
        logger.info(f"Password changed for user: {current_user['username']}")
        return {"message": "Password changed successfully"}
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to change password"
        )


@router.get("/list", response_model=List[User])
async def list_users(current_admin: dict = Depends(get_current_admin)):
    """List all users (admin only)"""
    users = db.get_all_users()
    return [User(
        id=u["id"],
        username=u["username"],
        role=u["role"],
        created_at=u["created_at"]
    ) for u in users]


@router.get("/search", response_model=List[User])
async def search_users(
    query: str,
    current_admin: dict = Depends(get_current_admin)
):
    """Search users by username (admin only)"""
    users = db.search_users(query)
    return [User(
        id=u["id"],
        username=u["username"],
        role=u["role"],
        created_at=u["created_at"]
    ) for u in users]


@router.post("/create", response_model=User)
async def create_user(
    user_data: UserCreate,
    current_admin: dict = Depends(get_current_admin)
):
    """Create a new user (admin only)"""
    user_id = db.create_user(user_data.username, user_data.password, user_data.role)
    
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already exists"
        )
    
    user = db.get_user_by_id(user_id)
    logger.info(f"User created by admin: {user_data.username}")
    return User(
        id=user["id"],
        username=user["username"],
        role=user["role"],
        created_at=user["created_at"]
    )


@router.put("/{user_id}", response_model=User)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    current_admin: dict = Depends(get_current_admin)
):
    """Update user (admin only)"""
    user = db.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    if user_data.password is not None:
        db.update_user_password(user_id, user_data.password)
    
    if user_data.role is not None:
        db.update_user_role(user_id, user_data.role)
    
    user = db.get_user_by_id(user_id)
    logger.info(f"User updated by admin: {user['username']}")
    return User(
        id=user["id"],
        username=user["username"],
        role=user["role"],
        created_at=user["created_at"]
    )


@router.delete("/{user_id}")
async def delete_user(
    user_id: int,
    current_admin: dict = Depends(get_current_admin)
):
    """Delete user and all their sessions (admin only)"""
    user = db.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Delete all user's sessions
    session_service.delete_user_sessions(user_id)
    
    # Delete user
    if db.delete_user(user_id):
        logger.info(f"User deleted by admin: {user['username']}")
        return {"message": "User deleted successfully"}
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete user"
        )
