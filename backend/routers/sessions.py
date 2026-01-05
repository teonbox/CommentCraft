"""Session management endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, Request, UploadFile, File
from sqlalchemy.orm import Session as DBSession
from typing import List
from models import User
from schemas import SessionCreate, SessionResponse, SessionDetail, MessageResponse, MessageContent
from session_service import session_service
from config import config
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

def get_db(request: Request):
    db = request.app.state.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=SessionResponse, status_code=status.HTTP_201_CREATED)
async def create_session(session_data: SessionCreate, db: DBSession = Depends(get_db), user: User = Depends(lambda: None)):
    session = session_service.create_session(db, user.id, session_data.platform)
    return SessionResponse.from_orm(session)

@router.get("/", response_model=List[SessionResponse])
async def list_sessions(db: DBSession = Depends(get_db), user: User = Depends(lambda: None)):
    sessions = session_service.list_sessions(db, user.id)
    return [SessionResponse.from_orm(s) for s in sessions]

@router.get("/{session_id}", response_model=SessionDetail)
async def get_session(session_id: int, db: DBSession = Depends(get_db), user: User = Depends(lambda: None)):
    if not session_service.verify_session_owner(db, session_id, user.id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="会话不存在")
    data = session_service.get_session(session_id)
    if not data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="会话数据损坏")
    return SessionDetail(**data, messages=[MessageContent(**m) for m in data.get('messages', [])])

@router.delete("/{session_id}", response_model=MessageResponse)
async def delete_session(session_id: int, db: DBSession = Depends(get_db), user: User = Depends(lambda: None)):
    if not session_service.verify_session_owner(db, session_id, user.id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="会话不存在")
    session_service.delete_session(db, session_id)
    return MessageResponse(message="会话删除成功")

@router.post("/{session_id}/images", response_model=MessageResponse)
async def upload_image(session_id: int, file: UploadFile = File(...), db: DBSession = Depends(get_db), user: User = Depends(lambda: None)):
    if not session_service.verify_session_owner(db, session_id, user.id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="会话不存在")
    ext = file.filename.split('.')[-1].lower()
    if f".{ext}" not in config.allowed_extensions:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="不支持的图片格式")
    data = await file.read()
    if len(data) > config.max_image_size_mb * 1024 * 1024:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="图片大小超过限制")
    filename = session_service.save_image(session_id, data, file.filename)
    return MessageResponse(message=f"图片上传成功: {filename}")

@router.post("/cleanup", response_model=MessageResponse)
async def cleanup_user_sessions(db: DBSession = Depends(get_db), user: User = Depends(lambda: None)):
    count = session_service.cleanup_expired_sessions(db, user.id)
    return MessageResponse(message=f"清理了 {count} 个过期会话")
