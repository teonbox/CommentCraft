"""Session management API routes."""
import logging
from typing import List
from fastapi import APIRouter, HTTPException, status, Depends, UploadFile, File, Form
from app.models import (
    User, Session, SessionCreate, SessionResponse
)
from app.services.session_service import session_service
from app.api.dependencies import get_current_user
from app.core.config import config
from pathlib import Path
import aiofiles

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/", response_model=SessionResponse)
async def create_session(
    session_data: SessionCreate,
    current_user: User = Depends(get_current_user)
):
    """Create a new session."""
    # Validate platform
    valid_platforms = [p['id'] for p in config.platforms]
    if session_data.platform not in valid_platforms:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid platform. Must be one of: {', '.join(valid_platforms)}"
        )
    
    session = session_service.create_session(current_user.username, session_data.platform)
    return SessionResponse(
        id=session.id,
        platform=session.platform,
        title=session.title,
        created_at=session.created_at,
        updated_at=session.updated_at
    )

@router.get("/", response_model=List[SessionResponse])
async def list_sessions(
    current_user: User = Depends(get_current_user)
):
    """List all sessions for the current user."""
    sessions = session_service.list_user_sessions(current_user.username)
    return sessions

@router.get("/{session_id}", response_model=Session)
async def get_session(
    session_id: int,
    current_user: User = Depends(get_current_user)
):
    """Get a specific session."""
    session = session_service.get_session(session_id, current_user.username)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    return session

@router.delete("/{session_id}")
async def delete_session(
    session_id: int,
    current_user: User = Depends(get_current_user)
):
    """Delete a session."""
    success = session_service.delete_session(session_id, current_user.username)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    return {"message": "Session deleted successfully"}

@router.post("/{session_id}/upload")
async def upload_images(
    session_id: int,
    files: List[UploadFile] = File(...),
    current_user: User = Depends(get_current_user)
):
    """Upload images for a session."""
    # Verify session ownership
    session = session_service.get_session(session_id, current_user.username)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    # Check number of files
    if len(files) > config.max_images_per_session:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Maximum {config.max_images_per_session} images allowed per session"
        )
    
    # Get uploads directory
    uploads_dir = session_service.get_uploads_dir(session_id)
    
    # Save files
    uploaded_files = []
    max_size = config.max_image_size_mb * 1024 * 1024  # Convert to bytes
    
    for idx, file in enumerate(files):
        # Check file size
        contents = await file.read()
        if len(contents) > max_size:
            logger.warning(f"File {file.filename} exceeds size limit")
            continue
        
        # Generate filename
        file_ext = Path(file.filename).suffix if file.filename else '.jpg'
        filename = f"image_{idx}_{file.filename}" if file.filename else f"image_{idx}{file_ext}"
        file_path = uploads_dir / filename
        
        # Save file
        try:
            async with aiofiles.open(file_path, 'wb') as f:
                await f.write(contents)
            uploaded_files.append(str(file_path))
            logger.info(f"Image uploaded: {file_path}")
        except Exception as e:
            logger.error(f"Error saving file {filename}: {e}")
    
    return {
        "message": f"{len(uploaded_files)} images uploaded successfully",
        "files": uploaded_files
    }

@router.post("/{session_id}/cleanup")
async def cleanup_user_sessions(
    session_id: int,
    current_user: User = Depends(get_current_user)
):
    """Manually cleanup old sessions for the current user."""
    deleted_count = session_service.cleanup_user_sessions(current_user.username)
    logger.info(f"Manual cleanup triggered by user {current_user.username}: {deleted_count} sessions deleted")
    return {
        "message": f"Cleanup completed: {deleted_count} sessions deleted"
    }
