"""User management endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session as DBSession
from typing import List
from models import User
from schemas import UserCreate, UserUpdate, UserResponse, UserChangePassword, MessageResponse
from auth import get_current_user, get_current_admin_user
from session_service import session_service
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

def get_db(request: Request):
    db = request.app.state.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(lambda: None)):
    return UserResponse.from_orm(current_user)

@router.post("/me/change-password", response_model=MessageResponse)
async def change_own_password(password_data: UserChangePassword, db: DBSession = Depends(get_db), current_user: User = Depends(lambda: None)):
    if not current_user.verify_password(password_data.old_password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="旧密码错误")
    current_user.hashed_password = User.hash_password(password_data.new_password)
    db.commit()
    logger.info(f"User {current_user.username} changed password")
    return MessageResponse(message="密码修改成功")

@router.get("/", response_model=List[UserResponse])
async def list_users(db: DBSession = Depends(get_db), admin: User = Depends(lambda: None)):
    users = db.query(User).all()
    return [UserResponse.from_orm(u) for u in users]

@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user_data: UserCreate, db: DBSession = Depends(get_db), admin: User = Depends(lambda: None)):
    if db.query(User).filter(User.username == user_data.username).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="用户名已存在")
    user = User(username=user_data.username, hashed_password=User.hash_password(user_data.password), is_admin=user_data.is_admin)
    db.add(user)
    db.commit()
    db.refresh(user)
    logger.info(f"Created user {user.username}")
    return UserResponse.from_orm(user)

@router.put("/{user_id}", response_model=UserResponse)
async def update_user(user_id: int, user_data: UserUpdate, db: DBSession = Depends(get_db), admin: User = Depends(lambda: None)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")
    if user_data.password:
        user.hashed_password = User.hash_password(user_data.password)
    if user_data.is_admin is not None:
        user.is_admin = user_data.is_admin
    db.commit()
    logger.info(f"Updated user {user.username}")
    return UserResponse.from_orm(user)

@router.delete("/{user_id}", response_model=MessageResponse)
async def delete_user(user_id: int, db: DBSession = Depends(get_db), admin: User = Depends(lambda: None)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")
    if user.is_admin and db.query(User).filter(User.is_admin == True).count() == 1:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="不能删除最后一个管理员")
    # Delete user's sessions
    for session in user.sessions:
        session_service.delete_session(db, session.id)
    db.delete(user)
    db.commit()
    logger.info(f"Deleted user {user.username}")
    return MessageResponse(message="用户删除成功")
