"""Comment generation endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session as DBSession
from models import User, Prompt
from schemas import GenerateCommentRequest, GenerateTitleRequest, CommentResponse
from session_service import session_service
from bedrock_service import bedrock_service
from datetime import datetime
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

def get_db(request: Request):
    db = request.app.state.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/generate-title", response_model=CommentResponse)
async def generate_title(req: GenerateTitleRequest, db: DBSession = Depends(get_db), user: User = Depends(lambda: None)):
    if not session_service.verify_session_owner(db, req.session_id, user.id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="会话不存在")
    
    data = session_service.get_session(req.session_id)
    if not data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="会话数据损坏")
    
    # Get first user message as description
    description = next((m['content'] for m in data.get('messages', []) if m['role'] == 'user'), None)
    if not description and not req.force_regenerate:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="没有找到用户描述")
    
    try:
        prompt = db.query(Prompt).filter(Prompt.platform == data['platform'], Prompt.prompt_type == 'title', Prompt.is_active == True).first()
        prompt_text = prompt.content if prompt else "生成简短标题(不超过20字)"
        images = session_service.get_image_paths(req.session_id)
        title = bedrock_service.generate_title(description or "重新生成标题", images, data['platform'])
        session_service.update_session_title(db, req.session_id, title)
        return CommentResponse(content=title, timestamp=datetime.utcnow())
    except Exception as e:
        logger.error(f"Title generation failed: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"标题生成失败: {str(e)}")

@router.post("/generate", response_model=CommentResponse)
async def generate_comment(req: GenerateCommentRequest, db: DBSession = Depends(get_db), user: User = Depends(lambda: None)):
    if not session_service.verify_session_owner(db, req.session_id, user.id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="会话不存在")
    
    data = session_service.get_session(req.session_id)
    if not data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="会话数据损坏")
    
    try:
        # Add user message
        session_service.add_message(db, req.session_id, 'user', req.description)
        
        # Get prompt
        prompt = db.query(Prompt).filter(Prompt.platform == data['platform'], Prompt.prompt_type == 'comment', Prompt.is_active == True).first()
        if not prompt:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="未找到平台提示词")
        
        # Prepare prompt with images placeholder
        images = session_service.get_image_paths(req.session_id)
        images_text = "无图片" if not images else f"用户上传了 {len(images)} 张图片"
        prompt_text = prompt.content.replace('{images}', images_text)
        full_prompt = f"{prompt_text}\n\n用户描述：{req.description}"
        
        # Generate comment
        comment = bedrock_service.generate(full_prompt, images if not req.retry else None)
        
        # Add assistant message
        session_service.add_message(db, req.session_id, 'assistant', comment)
        
        return CommentResponse(content=comment, timestamp=datetime.utcnow())
    except Exception as e:
        logger.error(f"Comment generation failed: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"评论生成失败: {str(e)}")
