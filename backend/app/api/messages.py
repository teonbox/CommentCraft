"""
Message API routes.
"""
import logging
from fastapi import APIRouter, Depends, HTTPException, status

from app.core.security import get_current_user
from app.models.schemas import MessageListResponse
from app.services.session_service import session_service
from app.services.message_service import message_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/messages", tags=["messages"])


@router.get("/session/{session_id}", response_model=MessageListResponse)
async def get_session_messages(
    session_id: int,
    current_user: dict = Depends(get_current_user)
):
    """
    Get all messages for a session.
    
    Args:
        session_id: Session ID
        current_user: Current authenticated user
        
    Returns:
        List of messages
    """
    # Check if session exists and user has access
    session = session_service.get_session(session_id)
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="会话不存在"
        )
    
    if session['user_id'] != current_user.get('user_id'):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问此会话"
        )
    
    # Get messages
    messages = message_service.get_session_messages(session_id)
    
    logger.info(f"Retrieved {len(messages)} messages for session ID: {session_id}")
    
    return MessageListResponse(messages=messages)
