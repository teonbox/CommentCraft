"""Comment generation API routes."""
import logging
from typing import List, Optional
from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel
from app.models import User, GenerateResponse
from app.services.session_service import session_service
from app.services.database import db
from app.services.bedrock_service import bedrock_service
from app.api.dependencies import get_current_user
from datetime import datetime

logger = logging.getLogger(__name__)
router = APIRouter()

class GenerateTitleRequest(BaseModel):
    """Request model for title generation."""
    session_id: int
    text: str
    image_paths: Optional[List[str]] = None

class GenerateCommentRequest(BaseModel):
    """Request model for comment generation."""
    session_id: int
    text: str
    image_paths: Optional[List[str]] = None

@router.post("/title", response_model=GenerateResponse)
async def generate_title(
    request: GenerateTitleRequest,
    current_user: User = Depends(get_current_user)
):
    """Generate a title for a session."""
    # Get session
    session = session_service.get_session(request.session_id, current_user.username)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    # Get title template
    template = db.get_prompt_template(session.platform, "title")
    if not template:
        logger.error(f"No title template found for platform: {session.platform}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Title template not found"
        )
    
    # Generate title
    try:
        title = bedrock_service.generate_title(
            template.content,
            request.text,
            request.image_paths
        )
        
        if not title:
            logger.error("Title generation failed")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Title generation failed"
            )
        
        # Update session title
        session_service.update_title(request.session_id, current_user.username, title)
        logger.info(f"Title generated for session {request.session_id}: {title}")
        
        return GenerateResponse(
            content=title,
            timestamp=datetime.utcnow()
        )
    except Exception as e:
        logger.error(f"Error generating title: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating title: {str(e)}"
        )

@router.post("/comment", response_model=GenerateResponse)
async def generate_comment(
    request: GenerateCommentRequest,
    current_user: User = Depends(get_current_user)
):
    """Generate a comment for a session."""
    # Get session
    session = session_service.get_session(request.session_id, current_user.username)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    # Get comment template
    template = db.get_prompt_template(session.platform, "comment")
    if not template:
        logger.error(f"No comment template found for platform: {session.platform}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Comment template not found"
        )
    
    # Generate comment
    try:
        comment = bedrock_service.generate_comment(
            template.content,
            request.text,
            request.image_paths
        )
        
        if not comment:
            logger.error("Comment generation failed")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Comment generation failed"
            )
        
        # Add user message and assistant response to session
        session_service.add_message(
            request.session_id,
            current_user.username,
            "user",
            request.text,
            request.image_paths
        )
        session_service.add_message(
            request.session_id,
            current_user.username,
            "assistant",
            comment
        )
        
        logger.info(f"Comment generated for session {request.session_id}")
        
        return GenerateResponse(
            content=comment,
            timestamp=datetime.utcnow()
        )
    except Exception as e:
        logger.error(f"Error generating comment: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating comment: {str(e)}"
        )
