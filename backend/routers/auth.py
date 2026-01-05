"""Authentication endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session as DBSession
from datetime import timedelta
from models import User, LoginLog
from schemas import LoginRequest, TokenResponse, UserResponse
from auth import create_access_token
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

@router.post("/login", response_model=TokenResponse)
async def login(request: Request, login_data: LoginRequest, db: DBSession = Depends(get_db)):
    user = db.query(User).filter(User.username == login_data.username).first()
    if not user or not user.verify_password(login_data.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")
    
    expires_delta = timedelta(minutes=config.access_token_expire_minutes) if login_data.remember_me else timedelta(hours=1)
    access_token = create_access_token(data={"sub": user.username}, expires_delta=expires_delta)
    
    # Log login
    log = LoginLog(user_id=user.id, ip_address=request.client.host if request.client else None)
    db.add(log)
    db.commit()
    
    logger.info(f"User {user.username} logged in")
    return TokenResponse(access_token=access_token, user=UserResponse.from_orm(user))
