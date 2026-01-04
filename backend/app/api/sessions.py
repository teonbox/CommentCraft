"""
Session management API routes.
"""
import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status

from app.core.security import get_current_user
from app.models.schemas import (
    SessionCreate,
    SessionResponse,
    SessionListResponse,
    MessageResponseModel
)
from app.services.session_service import session_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/sessions", tags=["sessions"])


@router.get("", response_model=SessionListResponse)
async def list_sessions(current_user: dict = Depends(get_current_user)):
    """
    List all sessions for current user.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        List of user's sessions
    """
    user_id = current_user.get('user_id')
    sessions = session_service.list_user_sessions(user_id)
    
    logger.info(f"Listed {len(sessions)} sessions for user ID: {user_id}")
    
    return SessionListResponse(sessions=sessions)


@router.post("", response_model=SessionResponse)
async def create_session(
    session_data: SessionCreate,
    current_user: dict = Depends(get_current_user)
):
    """
    Create a new session.
    
    Args:
        session_data: Session creation data
        current_user: Current authenticated user
        
    Returns:
        Created session
    """
    user_id = current_user.get('user_id')
    session_id = session_service.create_session(user_id, session_data)
    
    # Get created session
    session = session_service.get_session(session_id)
    
    logger.info(f"Created session ID: {session_id} for user ID: {user_id}")
    
    return SessionResponse(
        id=session['id'],
        user_id=session['user_id'],
        platform=session['platform'],
        title=session['title'],
        status=session['status'],
        created_at=session['created_at'],
        updated_at=session['updated_at'],
        last_activity_at=session['last_activity_at']
    )


@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(
    session_id: int,
    current_user: dict = Depends(get_current_user)
):
    """
    Get session details.
    
    Args:
        session_id: Session ID
        current_user: Current authenticated user
        
    Returns:
        Session details
    """
    session = session_service.get_session(session_id)
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="会话不存在"
        )
    
    # Check ownership
    if session['user_id'] != current_user.get('user_id'):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问此会话"
        )
    
    return SessionResponse(
        id=session['id'],
        user_id=session['user_id'],
        platform=session['platform'],
        title=session['title'],
        status=session['status'],
        created_at=session['created_at'],
        updated_at=session['updated_at'],
        last_activity_at=session['last_activity_at']
    )


@router.delete("/{session_id}", response_model=MessageResponseModel)
async def delete_session(
    session_id: int,
    current_user: dict = Depends(get_current_user)
):
    """
    Delete session.
    
    Args:
        session_id: Session ID to delete
        current_user: Current authenticated user
        
    Returns:
        Success message
    """
    session = session_service.get_session(session_id)
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="会话不存在"
        )
    
    # Check ownership
    if session['user_id'] != current_user.get('user_id'):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权删除此会话"
        )
    
    # Delete session
    session_service.delete_session(session_id)
    
    logger.info(f"Deleted session ID: {session_id} by user ID: {current_user.get('user_id')}")
    
    return MessageResponseModel(message="会话删除成功")


@router.post("/cleanup", response_model=MessageResponseModel)
async def cleanup_expired_sessions(current_user: dict = Depends(get_current_user)):
    """
    Clean up expired sessions for current user.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        Success message with count
    """
    user_id = current_user.get('user_id')
    count = session_service.cleanup_expired_sessions(user_id)
    
    logger.info(f"Cleaned up {count} expired sessions for user ID: {user_id}")
    
    return MessageResponseModel(message=f"已清理 {count} 个过期会话")
