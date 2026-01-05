from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from app.models.schemas import SessionCreate, SessionResponse, GenerateCommentRequest, GenerateTitleRequest
from app.services.session_service import session_service
from app.services.ai_service import ai_service
from app.utils.auth import get_current_user
from app.config import config
from app.logger import logger
import os

router = APIRouter()


@router.post("/create", response_model=SessionResponse)
async def create_session(
    session_data: SessionCreate,
    current_user: dict = Depends(get_current_user)
):
    """Create a new session"""
    session_id = session_service.create_session(current_user["id"], session_data.platform)
    session = session_service.get_session(session_id)
    
    return SessionResponse(
        id=session["id"],
        title=session["title"],
        platform=session["platform"],
        created_at=session["created_at"],
        updated_at=session["updated_at"]
    )


@router.get("/list", response_model=List[SessionResponse])
async def list_sessions(current_user: dict = Depends(get_current_user)):
    """List all sessions for current user"""
    sessions = session_service.get_user_sessions(current_user["id"])
    return [SessionResponse(**s) for s in sessions]


@router.get("/{session_id}")
async def get_session(
    session_id: int,
    current_user: dict = Depends(get_current_user)
):
    """Get session details"""
    session = session_service.get_session(session_id)
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    if session["user_id"] != current_user["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this session"
        )
    
    return session


@router.delete("/{session_id}")
async def delete_session(
    session_id: int,
    current_user: dict = Depends(get_current_user)
):
    """Delete a session"""
    session = session_service.get_session(session_id)
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    if session["user_id"] != current_user["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this session"
        )
    
    if session_service.delete_session(session_id):
        logger.info(f"Session deleted: {session_id} by user {current_user['username']}")
        return {"message": "Session deleted successfully"}
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete session"
        )


@router.post("/upload-images/{session_id}")
async def upload_images(
    session_id: int,
    files: List[UploadFile] = File(...),
    current_user: dict = Depends(get_current_user)
):
    """Upload images to a session"""
    session = session_service.get_session(session_id)
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    if session["user_id"] != current_user["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this session"
        )
    
    # Check number of images
    current_image_count = len(session.get("images", []))
    if current_image_count + len(files) > config.upload.max_images_per_session:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot upload more than {config.upload.max_images_per_session} images per session"
        )
    
    uploaded_paths = []
    failed_uploads = []
    
    for file in files:
        try:
            # Check file extension
            file_ext = os.path.splitext(file.filename)[1].lower()
            if file_ext not in config.upload.allowed_extensions:
                failed_uploads.append({"filename": file.filename, "error": "File type not allowed"})
                continue
            
            # Check file size
            content = await file.read()
            if len(content) > config.upload.max_file_size_mb * 1024 * 1024:
                failed_uploads.append({"filename": file.filename, "error": "File too large"})
                continue
            
            # Save image
            image_path = session_service.save_image(session_id, content, file.filename)
            session_service.add_image_to_session(session_id, image_path)
            uploaded_paths.append(image_path)
            logger.info(f"Image uploaded: {file.filename} to session {session_id}")
            
        except Exception as e:
            logger.error(f"Failed to upload image {file.filename}: {e}")
            failed_uploads.append({"filename": file.filename, "error": str(e)})
    
    return {
        "uploaded": uploaded_paths,
        "failed": failed_uploads
    }


@router.post("/generate-title")
async def generate_title(
    request: GenerateTitleRequest,
    current_user: dict = Depends(get_current_user)
):
    """Generate title for a session"""
    session = session_service.get_session(request.session_id)
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    if session["user_id"] != current_user["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this session"
        )
    
    # Get first user message as description
    description = ""
    for msg in session["messages"]:
        if msg["role"] == "user":
            description = msg["content"]
            break
    
    if not description:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No description found in session"
        )
    
    # Get image paths
    image_paths = []
    for img_rel_path in session.get("images", []):
        full_path = session_service.get_image_path(img_rel_path)
        if os.path.exists(full_path):
            image_paths.append(full_path)
    
    # Generate title
    title = ai_service.generate_title(description, image_paths, session["platform"])
    
    if title:
        # Update session title
        session_service.update_title(request.session_id, title.strip())
        logger.info(f"Title generated for session {request.session_id}")
        return {"title": title.strip()}
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate title"
        )


@router.post("/generate-comment")
async def generate_comment(
    request: GenerateCommentRequest,
    current_user: dict = Depends(get_current_user)
):
    """Generate comment for a session"""
    session = session_service.get_session(request.session_id)
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
    
    if session["user_id"] != current_user["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this session"
        )
    
    # Add user message
    session_service.add_message(request.session_id, "user", request.description)
    
    # Get image paths
    image_paths = []
    for img_rel_path in session.get("images", []):
        full_path = session_service.get_image_path(img_rel_path)
        if os.path.exists(full_path):
            image_paths.append(full_path)
    
    # Prepare conversation history (only for follow-up messages)
    conversation_history = []
    if len(session["messages"]) > 1:
        # Build history from previous messages
        for msg in session["messages"][:-1]:  # Exclude the just-added message
            conversation_history.append({
                "role": msg["role"],
                "content": msg["content"]
            })
    
    # Generate comment
    comment = ai_service.generate_comment(
        request.description,
        image_paths,
        session["platform"],
        request.comment_type,
        conversation_history if conversation_history else None
    )
    
    if comment:
        # Add assistant message
        session_service.add_message(request.session_id, "assistant", comment)
        logger.info(f"Comment generated for session {request.session_id}")
        return {"comment": comment}
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate comment"
        )


@router.post("/cleanup")
async def cleanup_sessions(current_user: dict = Depends(get_current_user)):
    """Manually cleanup expired sessions for current user"""
    count = session_service.cleanup_expired_sessions(current_user["id"])
    logger.info(f"Manual cleanup by user {current_user['username']}: {count} sessions cleaned")
    return {"message": f"Cleaned up {count} expired sessions"}
