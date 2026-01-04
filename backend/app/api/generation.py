"""
Content generation API routes.
"""
import logging
from typing import List
from pathlib import Path
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
    UploadFile,
    File,
    Form
)

from app.core.security import get_current_user
from app.core.config import config
from app.models.schemas import (
    GenerateTitleResponse,
    GenerateCommentResponse,
    MessageResponseModel
)
from app.services.session_service import session_service
from app.services.message_service import message_service
from app.services.prompt_service import prompt_service
from app.services.ai_service import ai_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/generate", tags=["generate"])


def _validate_session_access(session_id: int, user_id: int):
    """
    Validate session exists and user has access.
    
    Args:
        session_id: Session ID
        user_id: User ID
        
    Returns:
        Session data
    """
    session = session_service.get_session(session_id)
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="会话不存在"
        )
    
    if session['user_id'] != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问此会话"
        )
    
    return session


def _save_uploaded_images(
    session_id: int,
    message_id: int,
    images: List[UploadFile]
) -> List[str]:
    """
    Save uploaded images to disk.
    
    Args:
        session_id: Session ID
        message_id: Message ID
        images: List of uploaded files
        
    Returns:
        List of saved image paths
    """
    if not images or len(images) == 0:
        return []
    
    # Validate number of images
    if len(images) > config.max_images_per_session:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"最多只能上传 {config.max_images_per_session} 张图片"
        )
    
    # Create session directory
    session_dir = Path(config.images_dir) / str(session_id)
    session_dir.mkdir(parents=True, exist_ok=True)
    
    saved_paths = []
    
    for idx, image in enumerate(images):
        try:
            # Validate file size
            content = image.file.read()
            file_size_mb = len(content) / (1024 * 1024)
            
            if file_size_mb > config.max_image_size_mb:
                logger.warning(f"Image {image.filename} exceeds size limit: {file_size_mb:.2f}MB")
                continue
            
            # Validate file format
            file_ext = Path(image.filename).suffix.lower().lstrip('.')
            if file_ext not in config.allowed_image_formats:
                logger.warning(f"Image {image.filename} has invalid format: {file_ext}")
                continue
            
            # Save file
            filename = f"msg_{message_id}_{idx}_{image.filename}"
            file_path = session_dir / filename
            
            with open(file_path, 'wb') as f:
                f.write(content)
            
            # Save to database
            relative_path = str(file_path.relative_to(Path.cwd()))
            message_service.save_image(session_id, message_id, relative_path)
            
            saved_paths.append(str(file_path))
            logger.info(f"Saved image: {filename}")
            
        except Exception as e:
            logger.error(f"Error saving image {image.filename}: {e}")
            continue
    
    return saved_paths


@router.post("/title", response_model=GenerateTitleResponse)
async def generate_title(
    session_id: int = Form(...),
    description: str = Form(...),
    images: List[UploadFile] = File(None),
    current_user: dict = Depends(get_current_user)
):
    """
    Generate title for session.
    
    Args:
        session_id: Session ID
        description: User description
        images: Optional uploaded images
        current_user: Current authenticated user
        
    Returns:
        Generated title
    """
    try:
        # Validate session access
        session = _validate_session_access(session_id, current_user.get('user_id'))
        
        # Create user message
        user_message_id = message_service.create_message(
            session_id,
            'user',
            description,
            'description'
        )
        
        # Save uploaded images
        image_paths = []
        if images:
            image_paths = _save_uploaded_images(session_id, user_message_id, images)
        
        # Get title prompt
        prompt = prompt_service.get_active_prompt(session['platform'], 'title')
        if not prompt:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="标题生成模板未配置"
            )
        
        # Generate title
        title = ai_service.generate_title(
            prompt['content'],
            description,
            image_paths
        )
        
        # Create assistant message
        assistant_message_id = message_service.create_message(
            session_id,
            'assistant',
            title,
            'title'
        )
        
        # Update session title
        session_service.update_session_title(session_id, title)
        
        logger.info(f"Generated title for session ID: {session_id}")
        
        return GenerateTitleResponse(
            title=title,
            message_id=assistant_message_id
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating title: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"生成标题失败: {str(e)}"
        )


@router.post("/comment", response_model=GenerateCommentResponse)
async def generate_comment(
    session_id: int = Form(...),
    description: str = Form(...),
    images: List[UploadFile] = File(None),
    current_user: dict = Depends(get_current_user)
):
    """
    Generate comment for session.
    
    Args:
        session_id: Session ID
        description: User description
        images: Optional uploaded images
        current_user: Current authenticated user
        
    Returns:
        Generated comment
    """
    try:
        # Validate session access
        session = _validate_session_access(session_id, current_user.get('user_id'))
        
        # Check if title exists, if not generate it first
        if not session['title']:
            # Get title prompt
            title_prompt = prompt_service.get_active_prompt(session['platform'], 'title')
            if title_prompt:
                try:
                    # Create temporary message for title generation
                    temp_message_id = message_service.create_message(
                        session_id,
                        'user',
                        description,
                        'description'
                    )
                    
                    # Save images for title generation if any
                    temp_image_paths = []
                    if images:
                        temp_image_paths = _save_uploaded_images(session_id, temp_message_id, images)
                    
                    # Generate title
                    title = ai_service.generate_title(
                        title_prompt['content'],
                        description,
                        temp_image_paths
                    )
                    
                    # Update session title
                    session_service.update_session_title(session_id, title)
                    
                    # Create title message
                    message_service.create_message(
                        session_id,
                        'assistant',
                        title,
                        'title'
                    )
                    
                    logger.info(f"Auto-generated title for session ID: {session_id}")
                    
                except Exception as e:
                    logger.warning(f"Failed to auto-generate title: {e}")
                    # Continue with default title
                    default_title = f"新评论 - {session['platform']} - {session['created_at'][:10]}"
                    session_service.update_session_title(session_id, default_title)
        
        # Create user message
        user_message_id = message_service.create_message(
            session_id,
            'user',
            description,
            'description'
        )
        
        # Save uploaded images
        image_paths = []
        if images:
            image_paths = _save_uploaded_images(session_id, user_message_id, images)
        
        # Get comment prompt
        prompt = prompt_service.get_active_prompt(session['platform'], 'comment')
        if not prompt:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="评论生成模板未配置"
            )
        
        # Generate comment
        comment = ai_service.generate_comment(
            prompt['content'],
            description,
            image_paths
        )
        
        # Create assistant message
        assistant_message_id = message_service.create_message(
            session_id,
            'assistant',
            comment,
            'comment'
        )
        
        # Update session activity
        session_service.update_session_activity(session_id)
        
        logger.info(f"Generated comment for session ID: {session_id}")
        
        return GenerateCommentResponse(
            comment=comment,
            message_id=assistant_message_id
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating comment: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"生成评论失败: {str(e)}"
        )


@router.post("/optimize", response_model=GenerateCommentResponse)
async def optimize_comment(
    session_id: int = Form(...),
    feedback: str = Form(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Optimize comment based on user feedback.
    
    Args:
        session_id: Session ID
        feedback: User feedback
        current_user: Current authenticated user
        
    Returns:
        Optimized comment
    """
    try:
        # Validate session access
        session = _validate_session_access(session_id, current_user.get('user_id'))
        
        # Get conversation history
        messages = message_service.get_session_messages(session_id)
        
        if len(messages) < 2:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="需要先生成评论才能优化"
            )
        
        # Build conversation history for AI
        conversation_history = []
        
        # Get the first user message with images
        first_user_msg = None
        first_user_images = []
        
        for msg in messages:
            if msg.role == 'user' and msg.message_type == 'description':
                first_user_msg = msg
                first_user_images = msg.images
                break
        
        # Get comment prompt
        prompt = prompt_service.get_active_prompt(session['platform'], 'comment')
        if not prompt:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="评论生成模板未配置"
            )
        
        # Build conversation with previous messages
        for msg in messages:
            if msg.role == 'user':
                conversation_history.append({
                    "role": "user",
                    "content": [{"type": "text", "text": msg.content}]
                })
            elif msg.role == 'assistant' and msg.message_type in ['comment', 'optimization']:
                conversation_history.append({
                    "role": "assistant",
                    "content": [{"type": "text", "text": msg.content}]
                })
        
        # Create user feedback message
        user_message_id = message_service.create_message(
            session_id,
            'user',
            feedback,
            'optimization'
        )
        
        # Generate optimized comment
        optimized_comment = ai_service.optimize_comment(
            feedback,
            conversation_history
        )
        
        # Create assistant message
        assistant_message_id = message_service.create_message(
            session_id,
            'assistant',
            optimized_comment,
            'optimization'
        )
        
        # Update session activity
        session_service.update_session_activity(session_id)
        
        logger.info(f"Optimized comment for session ID: {session_id}")
        
        return GenerateCommentResponse(
            comment=optimized_comment,
            message_id=assistant_message_id
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error optimizing comment: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"优化评论失败: {str(e)}"
        )
