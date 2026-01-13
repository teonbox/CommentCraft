import os
import hashlib
import logging
from typing import List
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, status
from pathlib import Path

from models.schemas import (
    CreateSessionRequest,
    SessionListResponse,
    SessionDetail,
    ErrorResponse
)
from services.session_manager import SessionManager
from services.bedrock_service import BedrockService
from strategies.comment_strategy import get_strategy

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize services
session_manager = SessionManager()
bedrock_service = BedrockService()

# Constants
MAX_IMAGES = 20
MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5MB
ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}


@router.post("/sessions/create")
async def create_session(request: CreateSessionRequest):
    """Create a new session"""
    try:
        # Validate platform
        valid_platforms = ["大众点评", "携程旅游", "京东淘宝"]
        if request.platform not in valid_platforms:
            logger.warning(f"Invalid platform requested: {request.platform}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid platform. Must be one of: {', '.join(valid_platforms)}"
            )
        
        session_data = session_manager.create_session(request.platform)
        logger.info(f"Session {session_data['session_id']} created successfully")
        return session_data
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating session: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create session: {str(e)}"
        )


@router.get("/sessions/list", response_model=SessionListResponse)
async def list_sessions():
    """Get list of all sessions"""
    try:
        sessions = session_manager.list_sessions()
        logger.info(f"Retrieved {len(sessions)} sessions")
        return SessionListResponse(sessions=sessions)
    except Exception as e:
        logger.error(f"Error listing sessions: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list sessions: {str(e)}"
        )


@router.get("/sessions/{session_id}", response_model=SessionDetail)
async def get_session(session_id: int):
    """Get session details"""
    try:
        session_data = session_manager.get_session(session_id)
        
        if not session_data:
            logger.warning(f"Session {session_id} not found")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Session {session_id} not found"
            )
        
        logger.info(f"Retrieved session {session_id}")
        return session_data
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving session {session_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve session: {str(e)}"
        )


@router.delete("/sessions/{session_id}")
async def delete_session(session_id: int):
    """Delete a session"""
    try:
        success = session_manager.delete_session(session_id)
        
        if not success:
            logger.warning(f"Session {session_id} not found for deletion")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Session {session_id} not found"
            )
        
        logger.info(f"Session {session_id} deleted successfully")
        return {"message": f"Session {session_id} deleted successfully"}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting session {session_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete session: {str(e)}"
        )


@router.post("/sessions/{session_id}/generate-title")
async def generate_title(session_id: int):
    """Generate or regenerate session title"""
    try:
        session_data = session_manager.get_session(session_id)
        
        if not session_data:
            logger.warning(f"Session {session_id} not found")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Session {session_id} not found"
            )
        
        # Get the first user message
        conversation = session_data.get("conversation", [])
        if not conversation:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No conversation history to generate title from"
            )
        
        first_user_message = None
        first_user_images = None
        for msg in conversation:
            if msg["role"] == "user":
                first_user_message = msg["content"]
                first_user_images = msg.get("images")
                break
        
        if not first_user_message:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No user message found in conversation"
            )
        
        # Get strategy for platform
        strategy = get_strategy(session_data["platform"])
        prompt = strategy.get_title_prompt(first_user_message)
        
        # Prepare image paths if available
        image_paths = None
        if first_user_images:
            image_paths = [
                session_manager.get_image_path(session_id, img_path)
                for img_path in first_user_images
            ]
        
        # Generate title
        title = bedrock_service.generate_title(prompt, image_paths)
        
        # Update session with new title
        session_manager.update_title(session_id, title)
        
        logger.info(f"Generated title for session {session_id}: {title}")
        return {"title": title}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating title for session {session_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate title: {str(e)}"
        )


@router.post("/sessions/{session_id}/generate-comment")
async def generate_comment(
    session_id: int,
    message: str = Form(...),
    images: List[UploadFile] = File(default=[])
):
    """Generate a comment with optional image uploads"""
    try:
        session_data = session_manager.get_session(session_id)
        
        if not session_data:
            logger.warning(f"Session {session_id} not found")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Session {session_id} not found"
            )
        
        conversation = session_data.get("conversation", [])
        is_first_message = len(conversation) == 0
        
        # Validate images
        if images and len(images) > 0:
            # Check if this is a feedback round (not first message)
            if not is_first_message:
                logger.warning(f"Image upload attempted in feedback round for session {session_id}")
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Images can only be uploaded with the first message"
                )
            
            # Validate image count
            if len(images) > MAX_IMAGES:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Maximum {MAX_IMAGES} images allowed"
                )
            
            # Validate each image
            for image in images:
                # Check file extension
                file_ext = Path(image.filename).suffix.lower()
                if file_ext not in ALLOWED_EXTENSIONS:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Invalid file type: {file_ext}. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
                    )
                
                # Check file size
                content = await image.read()
                if len(content) > MAX_IMAGE_SIZE:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Image {image.filename} exceeds maximum size of 5MB"
                    )
                
                # Reset file pointer
                await image.seek(0)
        
        # Save images and get paths
        saved_image_paths = []
        image_paths_for_ai = []
        
        if images and len(images) > 0:
            for idx, image in enumerate(images):
                content = await image.read()
                
                # Generate unique filename
                file_ext = Path(image.filename).suffix.lower()
                file_hash = hashlib.md5(content).hexdigest()[:8]
                filename = f"image_{idx}_{file_hash}{file_ext}"
                
                # Save image
                relative_path = session_manager.save_image(session_id, filename, content)
                saved_image_paths.append(relative_path)
                
                # Get full path for AI processing
                full_path = session_manager.get_image_path(session_id, relative_path)
                image_paths_for_ai.append(full_path)
            
            logger.info(f"Saved {len(saved_image_paths)} images for session {session_id}")
        
        # Add user message to conversation
        session_manager.add_message(session_id, "user", message, saved_image_paths if saved_image_paths else None)
        
        # Get strategy for platform
        strategy = get_strategy(session_data["platform"])
        
        # Generate prompt
        prompt = strategy.get_comment_prompt(message, conversation)
        
        # Generate comment using Bedrock
        # For first message, include images; for feedback, only text
        ai_images = image_paths_for_ai if is_first_message else None
        generated_comment = bedrock_service.generate_comment(prompt, ai_images)
        
        # Add AI response to conversation
        session_manager.add_message(session_id, "assistant", generated_comment)
        
        # Check and generate title if this is the first message
        if is_first_message:
            try:
                title_prompt = strategy.get_title_prompt(message)
                title = bedrock_service.generate_title(title_prompt, image_paths_for_ai)
                session_manager.update_title(session_id, title)
                logger.info(f"Generated initial title for session {session_id}: {title}")
            except Exception as e:
                logger.error(f"Failed to generate title for session {session_id}: {str(e)}")
                # Continue even if title generation fails
        
        logger.info(f"Successfully generated comment for session {session_id}")
        return {
            "comment": generated_comment,
            "session_id": session_id
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating comment for session {session_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate comment: {str(e)}"
        )


@router.get("/guide")
async def get_guide():
    """Get usage guide content"""
    guide_content = {
        "title": "CommentCraft Usage Guide",
        "introduction": "CommentCraft helps you generate platform-specific comments with AI assistance.",
        "platforms": [
            {
                "name": "大众点评 (Dianping)",
                "description": "Restaurant and food review platform",
                "focus": "Food taste, atmosphere, service quality",
                "tone": "Casual and warm",
                "length": "100-300 characters",
                "tips": [
                    "Include specific dish names and your impressions",
                    "Mention the atmosphere and dining environment",
                    "Provide approximate cost per person",
                    "Suggest suitable dining scenarios (date, family, friends)",
                    "Be authentic and describe real experiences"
                ],
                "example": "这家店的小龙虾真的太赞了！麻辣鲜香，肉质饱满，配上他们家特制的蘸料简直绝配。环境也很不错，适合朋友聚会。人均80左右，性价比很高，强烈推荐！"
            },
            {
                "name": "携程旅游 (Ctrip Travel)",
                "description": "Travel and tourism review platform",
                "focus": "Attractions, travel experience, practical information",
                "tone": "Detailed and guide-like",
                "length": "150-400 characters",
                "tips": [
                    "Describe the main attractions and highlights",
                    "Include transportation details and accessibility",
                    "Mention the best time to visit",
                    "Provide practical tips for other travelers",
                    "Share estimated time needed for the visit",
                    "Include any costs or ticket information"
                ],
                "example": "故宫博物院绝对是北京必游景点！建议提前网上订票，早上8点开门就去，可以避开人群。游览需要3-4小时，一定要穿舒适的鞋子。珍宝馆和钟表馆特别值得一看。交通很方便，地铁1号线天安门东站下车即可。门票60元，学生半价。春秋季节最适合游览，天气舒适，景色也美。"
            },
            {
                "name": "京东淘宝 (JD/Taobao)",
                "description": "E-commerce product review platform",
                "focus": "Product quality, logistics, value for money",
                "tone": "Objective and detailed",
                "length": "50-200 characters",
                "tips": [
                    "Describe product appearance and quality",
                    "Share actual usage experience",
                    "Comment on logistics speed and packaging",
                    "Evaluate value for money",
                    "Mention seller service if relevant",
                    "Be honest about any pros and cons"
                ],
                "example": "商品质量很好，跟描述的一致。包装很仔细，物流也很快，第二天就收到了。用了几天感觉很不错，做工精细，功能齐全。客服态度也很好，有问必答。这个价格能买到这个质量的东西，性价比超高，值得购买！"
            }
        ],
        "workflow": [
            "1. Create a new session and select the target platform",
            "2. In the first message, provide your description and upload relevant images (up to 20)",
            "3. Review the AI-generated comment",
            "4. Provide feedback to refine the comment (text only, no new images)",
            "5. Continue refining until satisfied",
            "6. Copy the final comment to use on your target platform"
        ],
        "tips": [
            "Be specific and detailed in your descriptions",
            "Upload clear, relevant images for better results",
            "Provide constructive feedback to improve generated comments",
            "Each session is locked to one platform for consistency",
            "Sessions are saved permanently until you delete them"
        ]
    }
    
    logger.info("Guide content retrieved")
    return guide_content
